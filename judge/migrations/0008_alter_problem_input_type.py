# Generated migration for extended input types

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('judge', '0007_alter_problem_companies_alter_problem_related_topics_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='problem',
            name='input_type',
            field=models.CharField(
                choices=[
                    ('two_ints', 'Two Integers (a, b)'),
                    ('array_int', 'Array of Integers'),
                    ('two_arrays', 'Two Arrays of Integers'),
                    ('string', 'Single String'),
                    ('int', 'Single Integer'),
                    ('array_target', 'Array + Target Integer'),
                    ('two_strings', 'Two Strings'),
                    ('matrix', 'Matrix (2D Array of Integers)'),
                    ('linked_list', 'Linked List (space-separated values)'),
                    ('tree', 'Binary Tree (level-order, -1 = null)'),
                    ('graph', 'Graph (edges as "u v" lines, first line = n_nodes n_edges)'),
                ],
                default='two_ints',
                max_length=30,
            ),
        ),
    ]
