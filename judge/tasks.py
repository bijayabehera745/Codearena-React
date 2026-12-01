import docker
import time
import os
import base64
import math
import logging
from datetime import timedelta
from contextlib import closing, contextmanager
from django.utils import timezone
from celery import shared_task
from requests.exceptions import ReadTimeout
from .models import Submission
from . import signatures as S

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# INPUT TYPE SYSTEM
# ─────────────────────────────────────────────────────────────────────────────

def build_python_wrapper(input_type):
    # Each entry is one or more statements that produce `result`.
    # Multi-statement entries use semicolons so they stay on one f-string line.
    parse_lines = {
        # ── Existing ──────────────────────────────────────────────────────────
        'two_ints':
            'args=inp.strip().split(); '
            'result=Solution().solve(int(args[0]),int(args[1]))',
        'int':
            'result=Solution().solve(int(inp.strip()))',
        'array_int':
            'result=Solution().solve(list(map(int,inp.strip().split())))',
        'array_target':
            'lines=inp.strip().split("\\n"); '
            'result=Solution().solve(list(map(int,lines[0].split())),int(lines[1].strip()))',
        'two_arrays':
            'lines=inp.strip().split("\\n"); '
            'result=Solution().solve(list(map(int,lines[0].split())),list(map(int,lines[1].split())))',
        'string':
            'result=Solution().solve(inp.strip())',

        # ── Extended ──────────────────────────────────────────────────────────

        # two_strings: input is "hello|world" → solve("hello", "world")
        'two_strings':
            'parts=inp.strip().split("|",1); '
            'result=Solution().solve(parts[0],parts[1] if len(parts)>1 else "")',

        # matrix: rows separated by "|", cells space-separated
        # e.g. "1 2 3|4 5 6|7 8 9"  → [[1,2,3],[4,5,6],[7,8,9]]
        'matrix':
            'matrix=[list(map(int,r.split())) for r in inp.strip().split("|")]; '
            'result=Solution().solve(matrix)',

        # linked_list: space-separated values in one line → ListNode chain
        # A helper ListNode class is injected before the user code runs.
        # Input:  "1 2 3 4 5"
        # Output: whatever solve() returns; if it returns a ListNode, walk it.
        'linked_list':
            'vals=list(map(int,inp.strip().split())); '
            'head=None; '
            'node=None; '
            '[setattr(node,"next",type(node)(v)) or setattr(node,"next",None) '
            'for v in vals]; '  # placeholder — real build is in the preamble below
            'result=Solution().solve(_build_list(vals))',

        # tree: level-order, space-separated, -1 means null
        # e.g. "1 2 3 -1 -1 4 5"
        'tree':
            'vals=[None if v=="-1" else int(v) for v in inp.strip().split()]; '
            'result=Solution().solve(_build_tree(vals))',

        # graph: first line "n_nodes n_edges", then n_edges lines "u v"
        # Passed to solve(n, adj) where adj is List[List[int]] (0-indexed)
        'graph':
            'glines=inp.strip().split("\\n"); '
            'n,e=map(int,glines[0].split()); '
            'adj=[[] for _ in range(n)]; '
            '[adj[int(glines[i+1].split()[0])].append(int(glines[i+1].split()[1])) '
            'or adj[int(glines[i+1].split()[1])].append(int(glines[i+1].split()[0])) '
            'for i in range(e)]; '
            'result=Solution().solve(n,adj)',
    }

    parse_line = parse_lines.get(input_type, parse_lines['two_ints'])

    # ── Preamble: helper classes injected into the exec namespace ─────────────
    # These are only referenced by linked_list and tree parsers but harmless
    # for other types.
    preamble = [
        'class ListNode:',
        '    def __init__(self,val=0,next=None): self.val=val; self.next=next',
        'def _build_list(vals):',
        '    dummy=ListNode(0); cur=dummy',
        '    for v in vals: cur.next=ListNode(v); cur=cur.next',
        '    return dummy.next',
        'def _serialize_list(head):',
        '    out=[]',
        '    while head: out.append(str(head.val)); head=head.next',
        '    return " ".join(out)',
        'class TreeNode:',
        '    def __init__(self,val=0,left=None,right=None): self.val=val; self.left=left; self.right=right',
        'def _build_tree(vals):',
        '    if not vals or vals[0] is None: return None',
        '    root=TreeNode(vals[0]); q=[root]; i=1',
        '    while q and i<len(vals):',
        '        node=q.pop(0)',
        '        if i<len(vals) and vals[i] is not None:',
        '            node.left=TreeNode(vals[i]); q.append(node.left)',
        '        i+=1',
        '        if i<len(vals) and vals[i] is not None:',
        '            node.right=TreeNode(vals[i]); q.append(node.right)',
        '        i+=1',
        '    return root',
        'def _serialize_tree(root):',
        '    if not root: return ""',
        '    out=[]; q=[root]',
        '    while q:',
        '        n=q.pop(0)',
        '        if n: out.append(str(n.val)); q.append(n.left); q.append(n.right)',
        '        else: out.append("-1")',
        '    while out and out[-1]=="-1": out.pop()',
        '    return " ".join(out)',
    ]

    # ── Output serialiser: handles ListNode, TreeNode, list, scalar ───────────
    output_block = [
        '    if hasattr(result,"val") and hasattr(result,"next"):',   # ListNode
        '        print(_serialize_list(result))',
        '    elif hasattr(result,"val") and hasattr(result,"left"):',  # TreeNode
        '        print(_serialize_tree(result))',
        '    elif isinstance(result, list):',
        '        if result and isinstance(result[0], list):',          # 2-D matrix
        '            for row in result: print(" ".join(map(str,row)))',
        '        else:',
        '            print(" ".join(map(str, result)))',
        '    else:',
        '        print(result)',
    ]

    lines = (
        ['import sys, os, traceback']
        + preamble
        + [
            'try:',
            '    inp = os.environ.get("TEST_INPUT", "")',
            '    g = {}',
            '    exec(os.environ.get("USER_CODE", ""), g)',
            '    Solution = g["Solution"]',
            f'    {parse_line}',
        ]
        + output_block
        + [
            'except Exception:',
            '    traceback.print_exc()',
            '    sys.exit(1)',
        ]
    )
    return '\n'.join(lines)


CPP_HEADERS = """\
#include <bits/stdc++.h>
using namespace std;

// ── Linked list helpers ───────────────────────────────────────────────────────
struct ListNode {
    int val; ListNode* next;
    ListNode(int v=0, ListNode* n=nullptr): val(v), next(n) {}
};
ListNode* buildList(vector<int>& v) {
    ListNode dummy(0); ListNode* cur=&dummy;
    for(int x:v){ cur->next=new ListNode(x); cur=cur->next; }
    return dummy.next;
}
void printList(ListNode* h) {
    bool first=true;
    while(h){ if(!first)cout<<" "; cout<<h->val; h=h->next; first=false; }
    cout<<endl;
}

// ── Binary tree helpers ───────────────────────────────────────────────────────
struct TreeNode {
    int val; TreeNode *left,*right;
    TreeNode(int v=0,TreeNode* l=nullptr,TreeNode* r=nullptr): val(v),left(l),right(r) {}
};
TreeNode* buildTree(vector<int>& v) {
    if(v.empty()||v[0]==-1) return nullptr;
    TreeNode* root=new TreeNode(v[0]);
    queue<TreeNode*> q; q.push(root);
    int i=1;
    while(!q.empty()&&i<(int)v.size()){
        TreeNode* n=q.front(); q.pop();
        if(i<(int)v.size()&&v[i]!=-1){ n->left=new TreeNode(v[i]); q.push(n->left); } i++;
        if(i<(int)v.size()&&v[i]!=-1){ n->right=new TreeNode(v[i]); q.push(n->right); } i++;
    }
    return root;
}
void printTree(TreeNode* root){
    if(!root){cout<<""<<endl;return;}
    vector<string> out; queue<TreeNode*> q; q.push(root);
    while(!q.empty()){
        TreeNode* n=q.front(); q.pop();
        if(n){ out.push_back(to_string(n->val)); q.push(n->left); q.push(n->right); }
        else { out.push_back("-1"); }
    }
    while(!out.empty()&&out.back()=="-1") out.pop_back();
    for(int i=0;i<(int)out.size();i++){ if(i)cout<<" "; cout<<out[i]; }
    cout<<endl;
}

"""

CPP_MAINS = {
    'two_ints': """\
int main(){
    int a, b;
    cin >> a >> b;
    cout << Solution().solve(a, b) << endl;
    return 0;
}""",
    'int': """\
int main(){
    int n;
    cin >> n;
    cout << Solution().solve(n) << endl;
    return 0;
}""",
    'array_int': """\
int main(){
    vector<int> nums;
    int x;
    while(cin >> x) nums.push_back(x);
    Solution sol;
    cout << sol.solve(nums) << endl;
    return 0;
}""",
    'array_target': """\
int main(){
    string line1, line2;
    getline(cin, line1);
    getline(cin, line2);
    istringstream ss(line1);
    vector<int> nums;
    int x;
    while(ss >> x) nums.push_back(x);
    int target = stoi(line2);
    cout << Solution().solve(nums, target) << endl;
    return 0;
}""",
    'two_arrays': """\
int main(){
    string line1, line2;
    getline(cin, line1);
    getline(cin, line2);
    istringstream ss1(line1), ss2(line2);
    vector<int> a, b;
    int x;
    while(ss1 >> x) a.push_back(x);
    while(ss2 >> x) b.push_back(x);
    cout << Solution().solve(a, b) << endl;
    return 0;
}""",
    'string': """\
int main(){
    string s;
    getline(cin, s);
    cout << Solution().solve(s) << endl;
    return 0;
}""",

    # ── Extended ──────────────────────────────────────────────────────────────

    # two_strings: stdin is "hello|world"
    'two_strings': """\
int main(){
    string line;
    getline(cin, line);
    auto pos=line.find('|');
    string a=line.substr(0,pos), b=(pos==string::npos)?"":line.substr(pos+1);
    auto r=Solution().solve(a,b);
    cout << r << endl;
    return 0;
}""",

    # matrix: rows separated by "|", each row space-separated ints
    'matrix': """\
int main(){
    string line;
    getline(cin, line);
    vector<vector<int>> mat;
    istringstream rowstream(line);
    string rowtoken;
    while(getline(rowstream, rowtoken, '|')){
        vector<int> row;
        istringstream cs(rowtoken);
        int x; while(cs>>x) row.push_back(x);
        if(!row.empty()) mat.push_back(row);
    }
    auto r=Solution().solve(mat);
    if(r.empty()){ cout<<endl; return 0; }
    if(r[0].empty()||!r[0].empty()&&r[0].size()>=1){
        // check if nested (matrix output) or flat (vector<int>)
    }
    for(auto& row:r){
        for(int i=0;i<(int)row.size();i++){ if(i)cout<<" "; cout<<row[i]; }
        cout<<endl;
    }
    return 0;
}""",

    # linked_list: space-separated values on one line
    'linked_list': """\
int main(){
    vector<int> vals;
    int x; while(cin>>x) vals.push_back(x);
    ListNode* head=buildList(vals);
    ListNode* r=Solution().solve(head);
    printList(r);
    return 0;
}""",

    # tree: level-order values, -1 = null
    'tree': """\
int main(){
    vector<int> vals;
    int x; while(cin>>x) vals.push_back(x);
    TreeNode* root=buildTree(vals);
    TreeNode* r=Solution().solve(root);
    printTree(r);
    return 0;
}""",

    # graph: first line "n e", then e lines "u v" (0-indexed, undirected)
    'graph': """\
int main(){
    int n,e; cin>>n>>e;
    vector<vector<int>> adj(n);
    for(int i=0;i<e;i++){
        int u,v; cin>>u>>v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }
    cout << Solution().solve(n,adj) << endl;
    return 0;
}""",
}

JAVA_MAINS = {
    'two_ints': """\
import java.util.Scanner;
public class Main{
    public static void main(String[] a){
        Scanner sc=new Scanner(System.in);
        int x=sc.nextInt(), y=sc.nextInt();
        System.out.println(new Solution().solve(x,y));
    }
}""",
    'int': """\
import java.util.Scanner;
public class Main{
    public static void main(String[] a){
        Scanner sc=new Scanner(System.in);
        System.out.println(new Solution().solve(sc.nextInt()));
    }
}""",
    'array_int': """\
import java.util.*;
public class Main{
    public static void main(String[] a){
        Scanner sc=new Scanner(System.in);
        List<Integer> list=new ArrayList<>();
        while(sc.hasNextInt()) list.add(sc.nextInt());
        int[] nums=list.stream().mapToInt(i->i).toArray();
        Object r=new Solution().solve(nums);
        if(r instanceof int[]){
            int[] arr=(int[])r;
            StringBuilder sb=new StringBuilder();
            for(int i=0;i<arr.length;i++){if(i>0)sb.append(" ");sb.append(arr[i]);}
            System.out.println(sb);
        } else { System.out.println(r); }
    }
}""",
    'array_target': """\
import java.util.*;
public class Main{
    public static void main(String[] a) throws Exception{
        java.io.BufferedReader br=new java.io.BufferedReader(new java.io.InputStreamReader(System.in));
        String[] p=br.readLine().trim().split("\\\\s+");
        int target=Integer.parseInt(br.readLine().trim());
        int[] nums=Arrays.stream(p).mapToInt(Integer::parseInt).toArray();
        System.out.println(new Solution().solve(nums,target));
    }
}""",
    'two_arrays': """\
import java.util.*;
public class Main{
    public static void main(String[] a) throws Exception{
        java.io.BufferedReader br=new java.io.BufferedReader(new java.io.InputStreamReader(System.in));
        int[] x=Arrays.stream(br.readLine().trim().split("\\\\s+")).mapToInt(Integer::parseInt).toArray();
        int[] y=Arrays.stream(br.readLine().trim().split("\\\\s+")).mapToInt(Integer::parseInt).toArray();
        System.out.println(new Solution().solve(x,y));
    }
}""",
    'string': """\
import java.util.Scanner;
public class Main{
    public static void main(String[] a){
        Scanner sc=new Scanner(System.in);
        System.out.println(new Solution().solve(sc.nextLine()));
    }
}""",

    # two_strings: stdin is "hello|world"
    'two_strings': """\
public class Main{
    public static void main(String[] a) throws Exception{
        java.io.BufferedReader br=new java.io.BufferedReader(new java.io.InputStreamReader(System.in));
        String line=br.readLine();
        String[] parts=line.split("\\\\|",2);
        String s1=parts[0], s2=parts.length>1?parts[1]:"";
        System.out.println(new Solution().solve(s1,s2));
    }
}""",

    # matrix: rows separated by "|", cells space-separated
    'matrix': """\
import java.util.*;
public class Main{
    public static void main(String[] a) throws Exception{
        java.io.BufferedReader br=new java.io.BufferedReader(new java.io.InputStreamReader(System.in));
        String line=br.readLine();
        String[] rows=line.split("\\\\|");
        int[][] mat=new int[rows.length][];
        for(int i=0;i<rows.length;i++){
            String[] cells=rows[i].trim().split("\\\\s+");
            mat[i]=new int[cells.length];
            for(int j=0;j<cells.length;j++) mat[i][j]=Integer.parseInt(cells[j]);
        }
        int[][] r=new Solution().solve(mat);
        for(int[] row:r){
            StringBuilder sb=new StringBuilder();
            for(int i=0;i<row.length;i++){if(i>0)sb.append(" ");sb.append(row[i]);}
            System.out.println(sb);
        }
    }
}""",

    # linked_list: space-separated ints, returns ListNode
    'linked_list': """\
import java.util.*;
public class Main{
    static class ListNode{int val;ListNode next;ListNode(int v){val=v;}}
    static ListNode build(int[] v){
        ListNode d=new ListNode(0),c=d;
        for(int x:v){c.next=new ListNode(x);c=c.next;}
        return d.next;
    }
    static void print(ListNode h){
        StringBuilder sb=new StringBuilder();
        while(h!=null){if(sb.length()>0)sb.append(" ");sb.append(h.val);h=h.next;}
        System.out.println(sb);
    }
    public static void main(String[] a){
        Scanner sc=new Scanner(System.in);
        List<Integer> list=new ArrayList<>();
        while(sc.hasNextInt()) list.add(sc.nextInt());
        int[] vals=list.stream().mapToInt(i->i).toArray();
        print(new Solution().solve(build(vals)));
    }
}""",

    # tree: level-order, -1 = null
    'tree': """\
import java.util.*;
public class Main{
    static class TreeNode{int val;TreeNode left,right;TreeNode(int v){val=v;}}
    static TreeNode build(int[] v){
        if(v.length==0||v[0]==-1) return null;
        TreeNode root=new TreeNode(v[0]);
        Queue<TreeNode> q=new LinkedList<>(); q.add(root);
        int i=1;
        while(!q.isEmpty()&&i<v.length){
            TreeNode n=q.poll();
            if(i<v.length&&v[i]!=-1){n.left=new TreeNode(v[i]);q.add(n.left);} i++;
            if(i<v.length&&v[i]!=-1){n.right=new TreeNode(v[i]);q.add(n.right);} i++;
        }
        return root;
    }
    static void print(TreeNode root){
        if(root==null){System.out.println();return;}
        List<String> out=new ArrayList<>();
        Queue<TreeNode> q=new LinkedList<>(); q.add(root);
        while(!q.isEmpty()){
            TreeNode n=q.poll();
            if(n!=null){out.add(String.valueOf(n.val));q.add(n.left);q.add(n.right);}
            else out.add("-1");
        }
        while(!out.isEmpty()&&out.get(out.size()-1).equals("-1")) out.remove(out.size()-1);
        System.out.println(String.join(" ",out));
    }
    public static void main(String[] a){
        Scanner sc=new Scanner(System.in);
        List<Integer> list=new ArrayList<>();
        while(sc.hasNextInt()) list.add(sc.nextInt());
        int[] vals=list.stream().mapToInt(i->i).toArray();
        print(new Solution().solve(build(vals)));
    }
}""",

    # graph: first line "n e", then e lines "u v" (0-indexed, undirected)
    'graph': """\
import java.util.*;
public class Main{
    public static void main(String[] a) throws Exception{
        java.io.BufferedReader br=new java.io.BufferedReader(new java.io.InputStreamReader(System.in));
        String[] first=br.readLine().trim().split("\\\\s+");
        int n=Integer.parseInt(first[0]),e=Integer.parseInt(first[1]);
        List<List<Integer>> adj=new ArrayList<>();
        for(int i=0;i<n;i++) adj.add(new ArrayList<>());
        for(int i=0;i<e;i++){
            String[] edge=br.readLine().trim().split("\\\\s+");
            int u=Integer.parseInt(edge[0]),v=Integer.parseInt(edge[1]);
            adj.get(u).add(v); adj.get(v).add(u);
        }
        System.out.println(new Solution().solve(n,adj));
    }
}""",
}


def b64(text):
    """Base64-encode text so it survives shell quoting perfectly."""
    return base64.b64encode(text.encode('utf-8')).decode('ascii')


def format_stdin(input_data, input_type):
    if input_type in ('array_target', 'two_arrays'):
        return input_data.replace('|', '\n').strip()
    return input_data.strip()


# ─────────────────────────────────────────────────────────────────────────────
# TYPED-SIGNATURE SANDBOX (new judge path: compile once, real timeout, hardened)
# ─────────────────────────────────────────────────────────────────────────────

IMAGES = {
    'python': 'python@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b',
    'cpp':    'gcc@sha256:5c2f83335c97e233c80d2bc754bd5c46b2d9c32f236a765a4ac40a59f216c064',
    'java':   'amazoncorretto@sha256:45f029c659c0205534dee537231ba394daaea0b14ecbad59b55af9135a2c5211',
}

# timeout(1) exit codes meaning the case was killed for exceeding its limit
TLE_CODES = {124, 137, 143}


def _sh(container, cmd):
    """Run `sh -c cmd`; return (exit_code, combined_output)."""
    r = container.exec_run(['sh', '-c',
                            f'({cmd}) >/tmp/build.log 2>&1; '
                            'rc=$?; head -c 8192 /tmp/build.log; exit "$rc"'])
    return r.exit_code, (r.output.decode('utf-8', 'replace') if r.output else '')


def _run_case(container, run_cmd, stdin, time_limit):
    """Pipe one test case to the compiled program under a hard timeout.
    Returns (exit_code, stdout). Input is base64-piped to survive shell quoting."""
    secs = max(1, int(math.ceil(time_limit)))  # integer secs: portable across coreutils/busybox
    b64 = base64.b64encode(stdin.encode('utf-8')).decode('ascii')
    cmd = (f'(ulimit -f 256; echo {b64} | base64 -d | timeout -s KILL {secs} {run_cmd}) '
           '>/tmp/case.out 2>/tmp/case.err; rc=$?; '
           'if [ "$(wc -c </tmp/case.out)" -gt 65536 ]; then echo "Output limit exceeded" >&2; exit 125; fi; '
           'head -c 65536 /tmp/case.out; '
           'head -c 4096 /tmp/case.err >&2; exit "$rc"')
    r = container.exec_run(['sh', '-c', cmd], demux=True)
    stdout = r.output[0] if r.output and r.output[0] else b''
    stderr = r.output[1] if r.output and r.output[1] else b''
    output = (stderr or stdout) if r.exit_code else stdout
    return r.exit_code, output.decode('utf-8', 'replace').strip()


def _signature_build(lang, sig, user_code):
    """Return (image, prep_cmd, compile_cmd|None, run_cmd) for a signature submission."""
    if lang not in IMAGES:
        return None, None, None, None
    src = {'python': S.driver_python, 'cpp': S.driver_cpp, 'java': S.driver_java}[lang](sig, user_code)
    enc = base64.b64encode(src.encode('utf-8')).decode('ascii')
    if lang == 'python':
        return IMAGES['python'], f'echo {enc} | base64 -d > /tmp/driver.py', None, 'python /tmp/driver.py'
    if lang == 'cpp':
        return (IMAGES['cpp'], f'echo {enc} | base64 -d > /tmp/main.cpp',
                'g++ -std=c++17 -O2 /tmp/main.cpp -o /tmp/main', '/tmp/main')
    return (IMAGES['java'], f'echo {enc} | base64 -d > /tmp/Main.java',
            'javac -d /tmp /tmp/Main.java', 'java -cp /tmp Main')


def _open_container(client, image, mem_mb):
    """Start a hardened, isolated, non-root sandbox container that idles until we exec into it."""
    return client.containers.run(
        image, command=['sleep', '150'], detach=True, auto_remove=True,
        mem_limit=f'{mem_mb}m',
        network_disabled=True,
        read_only=True, cap_drop=['ALL'], security_opt=['no-new-privileges'],
        pids_limit=128,
        nano_cpus=1_000_000_000,          # cap at 1 CPU
        user='nobody',                    # drop root inside the sandbox
        working_dir='/tmp',
        tmpfs={'/tmp': 'rw,exec,size=256m,mode=1777'},
    )


@contextmanager
def _sandbox(image, memory_limit):
    with closing(docker.from_env()) as client:
        container = _open_container(client, image, memory_limit)
        try:
            yield container
        finally:
            try:
                container.remove(force=True)
            except docker.errors.NotFound:
                pass  # The bounded-lifetime container already removed itself.


def _compile_in(container, prep_cmd, compile_cmd):
    """Write the source and compile once. Returns (ok, log); ok=False means CE."""
    rc, out = _sh(container, prep_cmd)
    if rc != 0:
        return False, out
    if compile_cmd:
        rc, out = _sh(container, compile_cmd)
        if rc != 0:
            return False, out
    return True, ''


def _evaluate_signature(submission, problem, test_cases):
    """Compile ONCE, then run every case under a real per-case timeout in one
    network-isolated, pid/cpu/mem-capped, non-root container.
    Returns (status, exec_time, detail)."""
    image, prep_cmd, compile_cmd, run_cmd = _signature_build(
        submission.language, problem.signature, submission.code)
    if image is None:
        return 'CE', 0.0, {'error': f'unsupported language: {submission.language}'}

    with _sandbox(image, problem.memory_limit) as container:
        ok, log = _compile_in(container, prep_cmd, compile_cmd)
        if not ok:
            return 'CE', 0.0, {'error': log[:2000]}

        cases = list(test_cases)
        total = len(cases)
        max_exec_time = 0.0
        for i, tc in enumerate(cases):
            start = time.monotonic()
            code, got = _run_case(container, run_cmd, tc.input_data, problem.time_limit)
            max_exec_time = max(max_exec_time, time.monotonic() - start)
            t = round(max_exec_time, 3)
            detail = {'case': i + 1, 'total': total}
            if tc.is_sample and not tc.is_hidden:
                detail.update(sample=True, input=tc.input_data, expected=tc.expected_output, got=got[:2000])
            if code in TLE_CODES:
                return 'TLE', t, detail
            if code != 0:
                return 'RE', t, detail
            if not S.matches(problem.signature, got, tc.expected_output):
                return 'WA', t, detail
        return 'A', round(max_exec_time, 3), {'total': total, 'passed': total}


@shared_task
def run_code(language, signature, code, inputs, time_limit, memory_limit, expected=None):
    """Ad-hoc Run (not persisted): execute `code` against each raw stdin in `inputs`.
    Returns {'compile_error': str|None, 'results': [{'input','got','status'}]}."""
    image, prep_cmd, compile_cmd, run_cmd = _signature_build(language, signature, code)
    if image is None:
        return {'compile_error': f'unsupported language: {language}', 'results': []}
    with _sandbox(image, memory_limit) as container:
        ok, log = _compile_in(container, prep_cmd, compile_cmd)
        if not ok:
            return {'compile_error': log[:4000], 'results': []}
        results = []
        for i, stdin in enumerate(inputs):
            ec, got = _run_case(container, run_cmd, stdin, time_limit)
            status = 'TLE' if ec in TLE_CODES else ('RE' if ec != 0 else 'OK')
            result = {'input': stdin, 'got': got[:4000], 'status': status}
            if expected is not None:
                result.update(expected=expected[i], passed=status == 'OK' and S.matches(signature, got, expected[i]))
            results.append(result)
        return {'compile_error': None, 'results': results}


# ─────────────────────────────────────────────────────────────────────────────
# LEGACY SANDBOX (input_type wrapper — kept for the un-migrated Kaggle problems)
# ─────────────────────────────────────────────────────────────────────────────
def _evaluate_legacy(submission, problem, test_cases, input_type):
    client = docker.from_env()
    lang          = submission.language
    final_status  = 'A'
    max_exec_time = 0.0

    for tc in test_cases:
        container = None
        try:
            stdin_data = format_stdin(tc.input_data, input_type)
            start_time = time.time()

            # PYTHON
            if lang == 'python':
                image   = IMAGES[lang]
                wrapper = build_python_wrapper(input_type)
                env     = {
                    'USER_CODE':  submission.code,
                    'TEST_INPUT': stdin_data,
                }
                command = ['python', '-c', wrapper]

            # C++
            # Strategy: base64-encode the full .cpp source and pass it as an
            # env var. Inside the container, a tiny Python3-free shell pipeline
            # decodes it: `base64 -d` is available in every Linux image.
            # No file mounting needed — zero Docker Desktop compatibility issues.
            elif lang == 'cpp':
                image     = IMAGES[lang]
                main_fn   = CPP_MAINS.get(input_type, CPP_MAINS['two_ints'])
                full_code = CPP_HEADERS + submission.code.strip() + '\n\n' + main_fn
                code_b64  = b64(full_code)
                env = {
                    'CODE_B64':   code_b64,
                    'TEST_INPUT': stdin_data,
                }
                # base64 -d decodes the source, writes it, then compiles
                command = [
                    'sh', '-c',
                    'echo "$CODE_B64" | base64 -d > /tmp/main.cpp && '
                    'g++ -std=c++17 /tmp/main.cpp -O2 -o /tmp/main || exit 255; '
                    'printf "%s" "$TEST_INPUT" | /tmp/main'
                ]

            # JAVA
            elif lang == 'java':
                image     = IMAGES[lang]
                main_cls  = JAVA_MAINS.get(input_type, JAVA_MAINS['two_ints'])
                full_code = submission.code.strip() + '\n\n' + main_cls
                code_b64  = b64(full_code)
                env = {
                    'CODE_B64':   code_b64,
                    'TEST_INPUT': stdin_data,
                }
                command = [
                    'sh', '-c',
                    'printf "%s" "$CODE_B64" | base64 -d > /tmp/Main.java && '
                    'javac /tmp/Main.java -d /tmp || exit 255; '
                    'printf "%s" "$TEST_INPUT" | java -cp /tmp Main'
                ]

            else:
                final_status = 'CE'
                break

            # RUN SANDBOX
            container = client.containers.run(
                image,
                command=command,
                environment=env,
                detach=True,
                mem_limit=f'{problem.memory_limit}m',
                network_disabled=True,
            )

            result        = container.wait(timeout=problem.time_limit + 15)
            elapsed       = time.time() - start_time
            max_exec_time = max(max_exec_time, elapsed)

            logs      = container.logs(stdout=True, stderr=True).decode('utf-8').strip()
            container.remove(force=True)
            container = None

            if result['StatusCode'] == 255:
                print(f'----> CE:\n{logs}', flush=True)
                final_status = 'CE'
                break
            elif result['StatusCode'] != 0:
                print(f'----> RE:\n{logs}', flush=True)
                final_status = 'RE'
                break

            user_out     = logs.replace('\r', '').strip()
            expected_out = tc.expected_output.replace('\r', '').strip()

            print(f'----> TC got={repr(user_out)} want={repr(expected_out)}', flush=True)

            if user_out != expected_out:
                final_status = 'WA'
                break

        except ReadTimeout:
            if container:
                container.remove(force=True)
            final_status = 'TLE'
            break

        except Exception as e:
            print(f'----> EXCEPTION: {e}', flush=True)
            if container:
                container.remove(force=True)
            final_status = 'RE'
            break

    return final_status, round(max_exec_time, 3)


@shared_task
def evaluate_submission(submission_id):
    try:
        submission = Submission.objects.select_related('problem').get(id=submission_id)
        problem    = submission.problem
        test_cases = list(problem.test_cases.order_by('pk'))
    except Submission.DoesNotExist:
        return 'Submission not found'

    if submission.status not in ('P', 'Pending'):
        return 'Already evaluated'
    try:
        if not test_cases or not type(problem).objects.published().filter(pk=problem.pk).exists():
            status, exec_time, detail = 'IE', None, None
        elif problem.signature:
            status, exec_time, detail = _evaluate_signature(submission, problem, test_cases)
        else:
            status, exec_time = _evaluate_legacy(submission, problem, test_cases, problem.input_type)
            detail = None
    except Exception:
        logger.exception('Judge failed on submission %s', submission_id)
        status, exec_time, detail = 'IE', None, None
    Submission.objects.filter(pk=submission_id, status__in=('P', 'Pending')).update(
        status=status, execution_time=exec_time, detail=detail)
    return f'Evaluated {submission_id} → {status}'


DAILY_AI_QUOTA = 5


@shared_task
def expire_stale_submissions():
    cutoff = timezone.now() - timedelta(minutes=20)
    return Submission.objects.filter(status__in=('P', 'Pending'), submitted_at__lt=cutoff).update(status='IE')


@shared_task
def reset_ai_quota():
    """Refill every user's daily AI-debug quota (scheduled via Celery beat)."""
    from .models import UserProfile
    today = timezone.localdate()
    n = UserProfile.objects.filter(quota_day__lt=today).update(ai_debugs_remaining=DAILY_AI_QUOTA, quota_day=today)
    return f'Reset AI quota for {n} profiles'
