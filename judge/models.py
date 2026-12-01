from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
from django.utils import timezone


class ProblemQuerySet(models.QuerySet):
    def published(self):
        if settings.JUDGE_VERIFIED_ONLY:
            return self.filter(verification_status='verified', signature__isnull=False)
        return self.exclude(verification_status='needs_review')


class Problem(models.Model):
    objects = ProblemQuerySet.as_manager()
    DIFFICULTY_CHOICES = [
        ('E', 'Easy'),
        ('M', 'Medium'),
        ('H', 'Hard'),
    ]

    VERIFICATION_CHOICES = [
        ('unverified',   'Unverified (legacy import)'),
        ('verified',     'Verified (reference solution passes)'),
        ('needs_review', 'Needs review (quarantined)'),
    ]

    # Tells the judge HOW to parse the test case input and call the solution
    INPUT_TYPE_CHOICES = [
        ('two_ints',      'Two Integers (a, b)'),
        ('array_int',     'Array of Integers'),
        ('two_arrays',    'Two Arrays of Integers'),
        ('string',        'Single String'),
        ('int',           'Single Integer'),
        ('array_target',  'Array + Target Integer'),
        # Extended types
        ('two_strings',   'Two Strings'),
        ('matrix',        'Matrix (2D Array of Integers)'),
        ('linked_list',   'Linked List (space-separated values)'),
        ('tree',          'Binary Tree (level-order, -1 = null)'),
        ('graph',         'Graph (edges as "u v" lines, first line = n_nodes n_edges)'),
    ]

    title            = models.CharField(max_length=200, db_index=True)
    slug             = models.SlugField(max_length=220, unique=True, null=True, blank=True, db_index=True)
    description      = models.TextField()
    difficulty       = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES)
    time_limit       = models.FloatField(default=1.0)
    memory_limit     = models.IntegerField(default=256)
    input_type       = models.CharField(max_length=30, choices=INPUT_TYPE_CHOICES, default='two_ints')

    # New typed-signature judge. When set, the codegen path in judge/signatures.py
    # is used instead of the legacy input_type wrapper.
    # {"function": str, "params": [{"name": str, "type": str}], "returns": str}
    signature           = models.JSONField(null=True, blank=True)
    verification_status = models.CharField(
        max_length=20, choices=VERIFICATION_CHOICES, default='unverified', db_index=True)
    review_reason       = models.TextField(blank=True, default='')
    
    is_premium      = models.BooleanField(default=False)
    asked_by_faang  = models.BooleanField(default=False)
    
    # Store companies as a list: ["Google", "Amazon", "Microsoft"]
    companies       = models.JSONField(default=list, blank=True, null=True)
    
    # Store topics as a list: ["Array", "Hash Table", "Binary Search"]
    related_topics  = models.JSONField(default=list, blank=True, null=True)
    
    # Stats from the Kaggle dataset
    acceptance_rate = models.FloatField(default=0.0)
    likes           = models.IntegerField(default=0)
    dislikes        = models.IntegerField(default=0)
    # NEW: Store multi-language templates
    # Expected format: {"python": "...", "cpp": "...", "java": "..."}
    templates        = models.JSONField(
        default=dict, 
        blank=True, 
        help_text="Dictionary of language-specific boilerplates",
        null=True
    )
    
    # Keep this for backward compatibility or as a default Python fallback
    boilerplate_code = models.TextField(blank=True)

    def __str__(self):
        return self.title


class TestCases(models.Model):
    problem         = models.ForeignKey(Problem, related_name='test_cases', on_delete=models.CASCADE)
    input_data      = models.TextField(help_text="For signature problems: one JSON value per parameter, newline-separated")
    expected_output = models.TextField()
    is_hidden       = models.BooleanField(default=True)
    is_sample       = models.BooleanField(default=False, help_text="Shown to the user as a worked example")

    def __str__(self):
        return f"Test Case for {self.problem.title}"


class Submission(models.Model):
    STATUS_CHOICES = [
        ('P',   'Pending'),
        ('A',   'Accepted'),
        ('WA',  'Wrong Answer'),
        ('TLE', 'Time Limit Exceeded'),
        ('CE',  'Compilation Error'),
        ('RE',  'Runtime Error'),
        ('IE',  'Judge unavailable'),
    ]

    user           = models.ForeignKey(User, on_delete=models.CASCADE)
    problem        = models.ForeignKey(Problem, on_delete=models.CASCADE)
    code           = models.TextField()
    language       = models.CharField(max_length=50, default='python')
    status         = models.CharField(max_length=30, choices=STATUS_CHOICES, default='P')
    execution_time = models.FloatField(null=True, blank=True)
    submitted_at   = models.DateTimeField(auto_now_add=True)
    # On a non-accepted verdict: {"case": idx, "total": n, "input": ..., "expected": ..., "got": ...}
    detail         = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.user.username} - {self.problem.title} - {self.status}"


class ReferenceSolution(models.Model):
    """A known-correct solution used to generate/verify test cases and gate admission."""
    problem      = models.ForeignKey(Problem, related_name='reference_solutions', on_delete=models.CASCADE)
    language     = models.CharField(max_length=50, default='python')
    code         = models.TextField()
    is_canonical = models.BooleanField(default=True)

    class Meta:
        unique_together = [('problem', 'language')]

    def __str__(self):
        return f"Reference ({self.language}) for {self.problem.title}"


class UserProfile(models.Model):
    user                  = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    ai_debugs_remaining   = models.IntegerField(default=5)
    quota_day             = models.DateField(default=timezone.localdate)

    def __str__(self):
        return f"{self.user.username}'s Profile"
