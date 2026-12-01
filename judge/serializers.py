from rest_framework import serializers
from .models import Problem, Submission


MAX_CODE_LENGTH = 24000
LANGUAGES = ('python', 'cpp', 'java')


def validate_code_size(value):
    if len(value.encode('utf-8')) > MAX_CODE_LENGTH:
        raise serializers.ValidationError('Source exceeds the 24,000-byte limit.')


class RunSerializer(serializers.Serializer):
    problem = serializers.PrimaryKeyRelatedField(queryset=Problem.objects.all())
    language = serializers.ChoiceField(choices=LANGUAGES, default='python')
    code = serializers.CharField(max_length=MAX_CODE_LENGTH, trim_whitespace=False, validators=[validate_code_size])
    stdin = serializers.CharField(required=False, allow_blank=True, max_length=32768,
                                  trim_whitespace=False)

    def get_fields(self):
        fields = super().get_fields()
        fields['problem'].queryset = Problem.objects.published()
        return fields


class ProblemSerializer(serializers.ModelSerializer):
    """List view — lightweight."""
    class Meta:
        model = Problem
        fields = [
            'id', 'slug', 'title', 'difficulty', 'is_premium',
            'asked_by_faang', 'companies', 'related_topics',
            'acceptance_rate', 'likes', 'dislikes',
        ]


class ProblemDetailSerializer(serializers.ModelSerializer):
    """Detail view — full statement, templates, signature, and sample cases."""
    samples = serializers.SerializerMethodField()

    class Meta:
        model = Problem
        fields = [
            'id', 'slug', 'title', 'description', 'difficulty', 'is_premium',
            'asked_by_faang', 'companies', 'related_topics',
            'acceptance_rate', 'likes', 'dislikes', 'templates',
            'signature', 'verification_status', 'samples', 'boilerplate_code',
        ]

    def get_samples(self, obj):
        # Sample cases are safe to expose with expected output (they're worked examples).
        return [
            {'input': tc.input_data, 'expected': tc.expected_output}
            for tc in obj.test_cases.filter(is_sample=True, is_hidden=False).order_by('pk')
        ]


class SubmissionSerializer(serializers.ModelSerializer):
    language = serializers.ChoiceField(choices=LANGUAGES, default='python')
    code = serializers.CharField(max_length=MAX_CODE_LENGTH, trim_whitespace=False, validators=[validate_code_size])
    detail = serializers.SerializerMethodField()
    problem_title = serializers.CharField(source='problem.title', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)

    def validate_problem(self, value):
        if not Problem.objects.published().filter(pk=value.pk).exists():
            raise serializers.ValidationError('Problem is unavailable.')
        return value

    def get_detail(self, obj):
        return visible_detail(obj.detail)

    class Meta:
        model = Submission
        fields = [
            'id', 'user', 'username',
            'problem', 'problem_title',
            'code', 'language',
            'status', 'execution_time', 'detail', 'submitted_at',
        ]
        read_only_fields = ['user', 'username', 'status', 'execution_time',
                            'detail', 'submitted_at', 'problem_title']


def visible_detail(detail):
    # Historical verdicts lack a visibility flag. They may contain hidden input.
    if isinstance(detail, dict) and 'case' in detail and not detail.get('sample'):
        return {k: detail[k] for k in ('case', 'total') if k in detail}
    return detail
