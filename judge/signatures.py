"""
Typed-signature judge engine.

A problem's `signature` is a language-agnostic JSON object:
    {"function": "twoSum",
     "params": [{"name": "nums", "type": "int[]"}, {"name": "target", "type": "int"}],
     "returns": "int[]"}

From it we generate, per language, a full runnable program = user/reference Solution
class + a driver that reads one JSON value per parameter (one per line on stdin),
calls the function, and prints the return value as canonical JSON.

Same driver serves both submission judging (Solution = user code) and testcase
generation/verification (Solution = reference code).

Supported types: int, long, bool, string, int[], string[], int[][], ListNode, TreeNode.
ListNode = JSON int array. TreeNode = level-order JSON array with null for missing nodes.
"""
import json

SUPPORTED = {"int", "long", "bool", "string", "int[]",
             "string[]", "int[][]", "ListNode", "TreeNode"}


def validate(sig):
    """Raise ValueError if the signature uses a type the engine can't codegen."""
    types = [p["type"] for p in sig["params"]] + [sig["returns"]]
    bad = [t for t in types if t not in SUPPORTED]
    if bad:
        raise ValueError(f"Unsupported type(s) in signature: {bad}")


def encode_stdin(args):
    """Args (a Python list, one per param) -> stdin the drivers expect."""
    return "\n".join(json.dumps(a, ensure_ascii=False, separators=(",", ":")) for a in args)


def normalize_stdin(signature, raw):
    """Validate user-supplied custom input before sending it to a native driver."""
    lines = raw.strip().split("\n")
    params = signature["params"]
    if len(lines) != len(params):
        raise ValueError("Enter one JSON value per parameter, one per line.")
    values = [json.loads(line) for line in lines]

    def valid(t, v):
        if t == "TreeNode":
            return isinstance(v, list) and all(n is None or valid("int", n) for n in v)
        if t == "ListNode":
            t = "int[]"
        if t.endswith("[]"):
            return isinstance(v, list) and all(valid(t[:-2], n) for n in v)
        if t in ("int", "long"):
            bits = 32 if t == "int" else 64
            return type(v) is int and -(1 << (bits - 1)) <= v < (1 << (bits - 1))
        if t == "string":
            if not isinstance(v, str):
                return False
            v.encode("utf-8")
            return True
        return t == "bool" and type(v) is bool

    for param, value in zip(params, values):
        if not valid(param["type"], value):
            raise ValueError(f"Expected {param['type']} for {param['name']}.")
    encoded = encode_stdin(values)
    if len(encoded.encode("utf-8")) > 32768:
        raise ValueError("Custom input exceeds 32,768 bytes.")
    return encoded


def canonical(s):
    """Canonical JSON string for output comparison (whitespace/format-insensitive)."""
    try:
        return json.dumps(json.loads(s), separators=(",", ":"))
    except Exception:
        return s.strip()


def matches(signature, actual, expected):
    if signature.get("comparison") == "unordered_int_array":
        try:
            values, target = json.loads(actual), json.loads(expected)
        except (ValueError, TypeError):
            return False
        return (isinstance(values, list) and isinstance(target, list)
                and all(type(v) is int for v in values)
                and sorted(values) == sorted(target))
    return canonical(actual) == canonical(expected)


# ═══════════════════════════════════════════════════════════════════════════════
# PYTHON
# ═══════════════════════════════════════════════════════════════════════════════
_PY_PREAMBLE = '''\
import sys, json
from typing import List, Optional
class ListNode:
    def __init__(self, val=0, next=None): self.val = val; self.next = next
class TreeNode:
    def __init__(self, val=0, left=None, right=None): self.val = val; self.left = left; self.right = right
def _to_list(a):
    d = ListNode(0); c = d
    for v in a: c.next = ListNode(v); c = c.next
    return d.next
def _from_list(h):
    out = []
    while h: out.append(h.val); h = h.next
    return out
def _to_tree(a):
    if not a or a[0] is None: return None
    it = iter(a); root = TreeNode(next(it)); q = [root]
    for node in q:
        try: lv = next(it)
        except StopIteration: break
        if lv is not None: node.left = TreeNode(lv); q.append(node.left)
        try: rv = next(it)
        except StopIteration: break
        if rv is not None: node.right = TreeNode(rv); q.append(node.right)
    return root
def _from_tree(root):
    if not root: return []
    out = []; q = [root]
    for n in q:
        if n: out.append(n.val); q.append(n.left); q.append(n.right)
        else: out.append(None)
    while out and out[-1] is None: out.pop()
    return out
'''


def _py_parse(t, expr):
    if t == "ListNode":
        return f"_to_list({expr})"
    if t == "TreeNode":
        return f"_to_tree({expr})"
    return expr  # scalars / arrays / matrices come straight from json.loads


def _py_serialize(t):
    if t == "ListNode":
        return "_from_list(result)"
    if t == "TreeNode":
        return "_from_tree(result)"
    return "result"


def driver_python(sig, solution_code):
    fn, params = sig["function"], sig["params"]
    reads = "\n".join(
        f"a{i} = {_py_parse(p['type'], f'json.loads(lines[{i}])')}" for i, p in enumerate(params))
    call = f"Solution().{fn}(" + \
        ", ".join(f"a{i}" for i in range(len(params))) + ")"
    return (_PY_PREAMBLE + solution_code +
            "\nlines = sys.stdin.read().split('\\n')\n" + reads +
            f"\nresult = {call}\n" +
            f"print(json.dumps({_py_serialize(sig['returns'])}, separators=(',',':')))\n")


# ═══════════════════════════════════════════════════════════════════════════════
# C++
# ═══════════════════════════════════════════════════════════════════════════════
_CPP_PREAMBLE = r'''
#include <bits/stdc++.h>
using namespace std;
struct ListNode{int val;ListNode*next;ListNode(int v=0,ListNode*n=nullptr):val(v),next(n){}};
struct TreeNode{int val;TreeNode*left,*right;TreeNode(int v=0):val(v),left(nullptr),right(nullptr){}};
struct J{const string&s;size_t i=0;J(const string&x):s(x){}
  void ws(){while(i<s.size()&&isspace((unsigned char)s[i]))i++;}
  bool null_(){ws();if(s.compare(i,4,"null")==0){i+=4;return true;}return false;}
  long long num(){ws();size_t j=i;if(s[i]=='-')i++;while(i<s.size()&&(isdigit((unsigned char)s[i])||strchr(".eE+-",s[i])))i++;return stoll(s.substr(j,i-j));}
  unsigned hex4(){unsigned n=stoul(s.substr(i,4),nullptr,16);i+=4;return n;}
  string str(){
    ws(); string out; i++;
    while(i<s.size() && s[i]!='"'){
      char c=s.at(i++);
      if(c!='\\'){out+=c;continue;}
      switch(c=s.at(i++)){
        case 'b':out+='\b';break; case 'f':out+='\f';break;
        case 'n':out+='\n';break; case 'r':out+='\r';break; case 't':out+='\t';break;
        case 'u':{
          unsigned u=hex4();
          if(u>=0xd800 && u<=0xdbff){
            if(s.substr(i,2)!="\\u")throw runtime_error("invalid surrogate");
            i+=2;unsigned low=hex4();
            if(low<0xdc00||low>0xdfff)throw runtime_error("invalid surrogate");
            u=0x10000+((u-0xd800)<<10)+(low-0xdc00);
          }
          if(u<0x80)out+=char(u);
          else{
            if(u<0x800)out+=char(0xc0|(u>>6));
            else{
              if(u<0x10000)out+=char(0xe0|(u>>12));
              else{out+=char(0xf0|(u>>18));out+=char(0x80|((u>>12)&63));}
              out+=char(0x80|((u>>6)&63));
            }
            out+=char(0x80|(u&63));
          }
          break;
        }
        default:out+=c;
      }
    }
    i++; return out;
  }
  bool boolean(){ws();if(s.compare(i,4,"true")==0){i+=4;return true;}i+=5;return false;}
  template<class F> void arr(F f){ws();i++;ws();if(s[i]==']'){i++;return;}while(true){f();ws();if(s[i]==','){i++;continue;}i++;break;}}
};
static vector<int> readIntArr(J&j){vector<int>v;j.arr([&]{v.push_back((int)j.num());});return v;}
static vector<string> readStrArr(J&j){vector<string>v;j.arr([&]{v.push_back(j.str());});return v;}
static vector<vector<int>> readIntMat(J&j){vector<vector<int>>m;j.arr([&]{m.push_back(readIntArr(j));});return m;}
static ListNode* readList(J&j){vector<int>v=readIntArr(j);ListNode d(0),*c=&d;for(int x:v){c->next=new ListNode(x);c=c->next;}return d.next;}
static TreeNode* readTree(J&j){vector<optional<int>>v;j.arr([&]{if(j.null_())v.push_back(nullopt);else v.push_back((int)j.num());});
  if(v.empty()||!v[0])return nullptr;TreeNode*root=new TreeNode(*v[0]);queue<TreeNode*>q;q.push(root);size_t i=1;
  while(!q.empty()&&i<v.size()){TreeNode*n=q.front();q.pop();
    if(i<v.size()&&v[i]){n->left=new TreeNode(*v[i]);q.push(n->left);}i++;
    if(i<v.size()&&v[i]){n->right=new TreeNode(*v[i]);q.push(n->right);}i++;}return root;}
static string wInt(long long x){return to_string(x);}
static string wIntArr(vector<int>&v){string r="[";for(size_t k=0;k<v.size();k++){if(k)r+=",";r+=to_string(v[k]);}return r+"]";}
static string wIntMat(vector<vector<int>>&m){string r="[";for(size_t k=0;k<m.size();k++){if(k)r+=",";r+=wIntArr(m[k]);}return r+"]";}
static string wStr(const string&s){
  static const char hex[]="0123456789abcdef";string r="\"";
  for(unsigned char c:s){
    if(c<32){r+="\\u00";r+=hex[c>>4];r+=hex[c&15];}
    else{if(c=='"'||c=='\\')r+='\\';r+=char(c);}
  }
  return r+"\"";
}
static string wStrArr(vector<string>&v){string r="[";for(size_t k=0;k<v.size();k++){if(k)r+=",";r+=wStr(v[k]);}return r+"]";}
static string wList(ListNode*h){vector<int>v;while(h){v.push_back(h->val);h=h->next;}return wIntArr(v);}
static string wTree(TreeNode*r){if(!r)return"[]";vector<string>o;queue<TreeNode*>q;q.push(r);
  while(!q.empty()){TreeNode*n=q.front();q.pop();if(n){o.push_back(to_string(n->val));q.push(n->left);q.push(n->right);}else o.push_back("null");}
  while(!o.empty()&&o.back()=="null")o.pop_back();string s="[";for(size_t k=0;k<o.size();k++){if(k)s+=",";s+=o[k];}return s+"]";}
'''

_CPP_TYPE = {"int": "int", "long": "long long", "bool": "bool", "string": "string",
             "int[]": "vector<int>", "string[]": "vector<string>", "int[][]": "vector<vector<int>>",
             "ListNode": "ListNode*", "TreeNode": "TreeNode*"}
_CPP_READ = {"int": "(int){j}.num()", "long": "{j}.num()", "bool": "{j}.boolean()", "string": "{j}.str()",
             "int[]": "readIntArr({j})", "string[]": "readStrArr({j})", "int[][]": "readIntMat({j})",
             "ListNode": "readList({j})", "TreeNode": "readTree({j})"}


def _cpp_write(t):
    return {"int": "wInt(result)", "long": "wInt(result)", "bool": "(result?string(\"true\"):string(\"false\"))",
            "string": "wStr(result)", "int[]": "wIntArr(result)", "string[]": "wStrArr(result)", "int[][]": "wIntMat(result)",
            "ListNode": "wList(result)", "TreeNode": "wTree(result)"}[t]


def driver_cpp(sig, solution_code):
    fn, params = sig["function"], sig["params"]
    decls = " ".join(f"string __l{i};" for i in range(len(params)))
    reads = "\n".join(
        f"    getline(cin,__l{i}); J j{i}(__l{i}); {_CPP_TYPE[p['type']]} a{i}={_CPP_READ[p['type']].format(j=f'j{i}')};"
        for i, p in enumerate(params))
    call = f"Solution().{fn}(" + \
        ", ".join(f"a{i}" for i in range(len(params))) + ")"
    ret = _CPP_TYPE[sig["returns"]]
    return (_CPP_PREAMBLE + solution_code +
            f"\nint main(){{\n    {decls}\n{reads}\n    {ret} result={call};\n"
            f"    cout<<{_cpp_write(sig['returns'])}<<endl;\n    return 0;\n}}\n")


# ═══════════════════════════════════════════════════════════════════════════════
# JAVA
# ═══════════════════════════════════════════════════════════════════════════════
_JAVA_PREAMBLE = r'''
import java.util.*;
class ListNode{int val;ListNode next;ListNode(int v){val=v;}}
class TreeNode{int val;TreeNode left,right;TreeNode(int v){val=v;}}
class J{String s;int i=0;J(String x){s=x;}
  void ws(){while(i<s.length()&&Character.isWhitespace(s.charAt(i)))i++;}
  boolean isNull(){ws();if(s.startsWith("null",i)){i+=4;return true;}return false;}
  long num(){ws();int j=i;if(s.charAt(i)=='-')i++;while(i<s.length()&&(Character.isDigit(s.charAt(i))||"+-.eE".indexOf(s.charAt(i))>=0))i++;return Long.parseLong(s.substring(j,i));}
  String str(){
    ws();StringBuilder out=new StringBuilder();i++;
    while(s.charAt(i)!='"'){
      char c=s.charAt(i++);
      if(c=='\\'){
        c=s.charAt(i++);
        switch(c){
          case 'b':c='\b';break;case 'f':c='\f';break;
          case 'n':c='\n';break;case 'r':c='\r';break;case 't':c='\t';break;
          case 'u':c=(char)Integer.parseInt(s.substring(i,i+4),16);i+=4;break;
        }
      }
      out.append(c);
    }
    i++;return out.toString();
  }
  boolean bool(){ws();if(s.startsWith("true",i)){i+=4;return true;}i+=5;return false;}
  List<Integer> intArr(){List<Integer> v=new ArrayList<>();ws();i++;ws();if(s.charAt(i)==']'){i++;return v;}while(true){v.add((int)num());ws();if(s.charAt(i)==','){i++;continue;}i++;break;}return v;}
  List<String> strArr(){List<String> v=new ArrayList<>();ws();i++;ws();if(s.charAt(i)==']'){i++;return v;}while(true){v.add(str());ws();if(s.charAt(i)==','){i++;continue;}i++;break;}return v;}
  List<List<Integer>> intMat(){List<List<Integer>> m=new ArrayList<>();ws();i++;ws();if(s.charAt(i)==']'){i++;return m;}while(true){m.add(intArr());ws();if(s.charAt(i)==','){i++;continue;}i++;break;}return m;}
  List<Integer> nullIntArr(){List<Integer> v=new ArrayList<>();ws();i++;ws();if(s.charAt(i)==']'){i++;return v;}while(true){if(isNull())v.add(null);else v.add((int)num());ws();if(s.charAt(i)==','){i++;continue;}i++;break;}return v;}
}
class IO{
  static int[] intArr(List<Integer> v){int[] a=new int[v.size()];for(int k=0;k<a.length;k++)a[k]=v.get(k);return a;}
  static String[] strArr(List<String> v){return v.toArray(new String[0]);}
  static int[][] intMat(List<List<Integer>> m){int[][] a=new int[m.size()][];for(int k=0;k<a.length;k++)a[k]=intArr(m.get(k));return a;}
  static ListNode toList(List<Integer> v){ListNode d=new ListNode(0),c=d;for(int x:v){c.next=new ListNode(x);c=c.next;}return d.next;}
  static TreeNode toTree(List<Integer> v){if(v.isEmpty()||v.get(0)==null)return null;TreeNode root=new TreeNode(v.get(0));Queue<TreeNode> q=new LinkedList<>();q.add(root);int i=1;
    while(!q.isEmpty()&&i<v.size()){TreeNode n=q.poll();if(i<v.size()&&v.get(i)!=null){n.left=new TreeNode(v.get(i));q.add(n.left);}i++;if(i<v.size()&&v.get(i)!=null){n.right=new TreeNode(v.get(i));q.add(n.right);}i++;}return root;}
  static String w(int[] a){StringBuilder b=new StringBuilder("[");for(int k=0;k<a.length;k++){if(k>0)b.append(",");b.append(a[k]);}return b.append("]").toString();}
  static String wMat(int[][] m){StringBuilder b=new StringBuilder("[");for(int k=0;k<m.length;k++){if(k>0)b.append(",");b.append(w(m[k]));}return b.append("]").toString();}
  static String wStr(String s){
    StringBuilder b=new StringBuilder("\"");
    for(char c:s.toCharArray()){
      if(c<32)b.append(String.format("\\u%04x",(int)c));
      else{if(c=='"'||c=='\\')b.append('\\');b.append(c);}
    }
    return b.append("\"").toString();
  }
  static String wStrArr(String[] a){StringBuilder b=new StringBuilder("[");for(int k=0;k<a.length;k++){if(k>0)b.append(",");b.append(wStr(a[k]));}return b.append("]").toString();}
  static String wList(ListNode h){List<Integer> v=new ArrayList<>();while(h!=null){v.add(h.val);h=h.next;}return w(intArr(v));}
  static String wTree(TreeNode r){if(r==null)return "[]";List<String> o=new ArrayList<>();Queue<TreeNode> q=new LinkedList<>();q.add(r);
    while(!q.isEmpty()){TreeNode n=q.poll();if(n!=null){o.add(""+n.val);q.add(n.left);q.add(n.right);}else o.add("null");}
    while(!o.isEmpty()&&o.get(o.size()-1).equals("null"))o.remove(o.size()-1);return "["+String.join(",",o)+"]";}
}
'''

_JAVA_TYPE = {"int": "int", "long": "long", "bool": "boolean", "string": "String",
              "int[]": "int[]", "string[]": "String[]", "int[][]": "int[][]",
              "ListNode": "ListNode", "TreeNode": "TreeNode"}
_JAVA_READ = {"int": "(int){j}.num()", "long": "{j}.num()", "bool": "{j}.bool()", "string": "{j}.str()",
              "int[]": "IO.intArr({j}.intArr())", "string[]": "IO.strArr({j}.strArr())",
              "int[][]": "IO.intMat({j}.intMat())", "ListNode": "IO.toList({j}.intArr())",
              "TreeNode": "IO.toTree({j}.nullIntArr())"}


def _java_write(t):
    return {"int": "String.valueOf(result)", "long": "String.valueOf(result)", "bool": "(result?\"true\":\"false\")",
            "string": "IO.wStr(result)", "int[]": "IO.w(result)", "string[]": "IO.wStrArr(result)", "int[][]": "IO.wMat(result)",
            "ListNode": "IO.wList(result)", "TreeNode": "IO.wTree(result)"}[t]


def driver_java(sig, solution_code):
    fn, params = sig["function"], sig["params"]
    reads = "\n".join(
        f"        J j{i}=new J(br.readLine()); {_JAVA_TYPE[p['type']]} a{i}={_JAVA_READ[p['type']].format(j=f'j{i}')};"
        for i, p in enumerate(params))
    call = f"new Solution().{fn}(" + \
        ", ".join(f"a{i}" for i in range(len(params))) + ")"
    ret = _JAVA_TYPE[sig["returns"]]
    return (_JAVA_PREAMBLE + solution_code +
            "\npublic class Main{\n    public static void main(String[] x) throws Exception{\n"
            "        java.io.BufferedReader br=new java.io.BufferedReader(new java.io.InputStreamReader(System.in));\n"
            f"{reads}\n        {ret} result={call};\n        System.out.println({_java_write(sig['returns'])});\n    }}\n}}\n")


DRIVERS = {"python": driver_python, "cpp": driver_cpp, "java": driver_java}


# ═══════════════════════════════════════════════════════════════════════════════
# Editor stubs (per-language empty Solution matching the signature)
# ═══════════════════════════════════════════════════════════════════════════════
_PY_HINT = {"int": "int", "long": "int", "bool": "bool", "string": "str", "int[]": "List[int]",
            "string[]": "List[str]", "int[][]": "List[List[int]]", "ListNode": "Optional[ListNode]",
            "TreeNode": "Optional[TreeNode]"}


def stub(sig, lang):
    fn, params, ret = sig["function"], sig["params"], sig["returns"]
    if lang == "python":
        args = ", ".join(f"{p['name']}: {_PY_HINT[p['type']]}" for p in params)
        return (f"class Solution:\n    def {fn}(self, {args}) -> {_PY_HINT[ret]}:\n        # Write your solution here\n        pass\n")
    if lang == "cpp":
        args = ", ".join(f"{_CPP_TYPE[p['type']]} {p['name']}" for p in params)
        z = {"int": "0", "long": "0", "bool": "false", "string": "\"\"", "int[]": "{}", "string[]": "{}",
             "int[][]": "{}", "ListNode": "nullptr", "TreeNode": "nullptr"}[ret]
        return (f"class Solution {{\npublic:\n    {_CPP_TYPE[ret]} {fn}({args}) {{\n        // Write your solution here\n        return {z};\n    }}\n}};\n")
    if lang == "java":
        args = ", ".join(
            f"{_JAVA_TYPE[p['type']]} {p['name']}" for p in params)
        z = {"int": "0", "long": "0", "bool": "false", "string": "\"\"", "int[]": "new int[]{}",
             "string[]": "new String[]{}", "int[][]": "new int[][]{}", "ListNode": "null", "TreeNode": "null"}[ret]
        return (f"class Solution {{\n    public {_JAVA_TYPE[ret]} {fn}({args}) {{\n        // Write your solution here\n        return {z};\n    }}\n}}\n")
    raise ValueError(lang)
