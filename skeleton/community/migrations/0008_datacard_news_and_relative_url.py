from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('community', '0007_post_view_count'),
    ]

    operations = [
        migrations.AlterField(
            model_name='datacard',
            name='card_type',
            field=models.CharField(choices=[('deposit', '예금'), ('saving', '적금'), ('stock', '주식/ETF'), ('dart', 'DART 공시'), ('news', '금융 뉴스'), ('video', '교육 영상'), ('prescription', '오늘의 학습 처방')], max_length=20),
        ),
        migrations.AlterField(
            model_name='datacard',
            name='url',
            field=models.CharField(blank=True, max_length=500),
        ),
    ]
