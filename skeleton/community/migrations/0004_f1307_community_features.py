import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('community', '0003_alter_comment_id_alter_post_id'),
        ('graph', '0002_alter_concept_id_alter_userknowledge_id_relationship'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='comment',
            name='author_mastery_snapshot',
            field=models.FloatField(default=0.0),
        ),
        migrations.AddField(
            model_name='post',
            name='author_mastery_snapshot',
            field=models.FloatField(default=0.0),
        ),
        migrations.AddField(
            model_name='post',
            name='diagnosis_codes',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='post',
            name='post_type',
            field=models.CharField(
                choices=[('discussion', '일반 토론'), ('journal', '투자 처방 후기'), ('poll', '투자 종목 투표')],
                default='discussion',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='post',
            name='knowledge_tags',
            field=models.ManyToManyField(blank=True, related_name='community_posts', to='graph.concept'),
        ),
        migrations.CreateModel(
            name='DataCard',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('card_type', models.CharField(choices=[('deposit', '예금'), ('saving', '적금'), ('stock', '주식/ETF'), ('dart', 'DART 공시'), ('video', '교육 영상'), ('prescription', '오늘의 학습 처방')], max_length=20)),
                ('external_id', models.CharField(blank=True, max_length=120)),
                ('title', models.CharField(max_length=200)),
                ('subtitle', models.CharField(blank=True, max_length=200)),
                ('url', models.URLField(blank=True, max_length=500)),
                ('payload', models.JSONField(blank=True, default=dict)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('post', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='data_cards', to='community.post')),
            ],
        ),
        migrations.CreateModel(
            name='Poll',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('question', models.CharField(max_length=200)),
                ('closes_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('post', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='poll', to='community.post')),
            ],
        ),
        migrations.CreateModel(
            name='Vote',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('choice', models.CharField(choices=[('buy', '매수'), ('sell', '매도'), ('hold', '관망')], max_length=10)),
                ('mastery_snapshot', models.FloatField(default=0.0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('poll', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='votes', to='community.poll')),
                ('voter', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='community_votes', to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.AddConstraint(
            model_name='vote',
            constraint=models.UniqueConstraint(fields=('poll', 'voter'), name='unique_poll_vote'),
        ),
    ]
