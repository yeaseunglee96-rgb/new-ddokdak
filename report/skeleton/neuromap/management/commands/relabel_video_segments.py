from django.core.management.base import BaseCommand

from neuromap.models import VideoSegment
from neuromap.taxonomy import classify_script_chunk


class Command(BaseCommand):
    help = (
        "이미 저장된 VideoSegment.text(자막 원문)로 label만 다시 계산한다. "
        "taxonomy.classify_script_chunk의 라벨 추출 로직을 바꾼 뒤, 유튜브를 다시 안 불러도 "
        "기존 데이터의 라벨만 갱신하고 싶을 때 쓴다."
    )

    def handle(self, *args, **options):
        updated = 0
        unchanged = 0
        for segment in VideoSegment.objects.all():
            result = classify_script_chunk(segment.text, min_score=2)
            new_label = result[2] if result else segment.label
            if new_label != segment.label:
                segment.label = new_label
                segment.save(update_fields=["label"])
                updated += 1
            else:
                unchanged += 1

        self.stdout.write(self.style.SUCCESS(f"라벨 갱신: {updated}개 변경, {unchanged}개 동일"))
