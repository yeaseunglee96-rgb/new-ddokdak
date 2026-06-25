"""예적금 데이터 수집/갱신 관리 명령.

    python manage.py update_finlife            # 예금 + 적금 모두
    python manage.py update_finlife --only deposit
    python manage.py update_finlife --only saving

cron / Windows 작업 스케줄러 / django-crontab / Celery beat 등에서
이 명령을 주기적으로 호출하면 F1303-1⑤의 자동 갱신이 완성된다.
"""
from django.core.management.base import BaseCommand, CommandError

from finlife.services import (
    update_deposit_products,
    update_saving_products,
    FinlifeAPIError,
)


class Command(BaseCommand):
    help = '금융감독원 finlife API에서 중복을 제외한 신규 예적금 데이터만 저장합니다.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--only',
            choices=['deposit', 'saving'],
            help='한 종류만 갱신 (deposit | saving). 생략 시 둘 다 갱신.',
        )

    def handle(self, *args, **options):
        only = options.get('only')
        try:
            if only != 'saving':
                d = update_deposit_products()
                self.stdout.write(self.style.SUCCESS(
                    (
                        f"[정기예금] 신규 상품 {d['products_created']}건 / "
                        f"신규 옵션 {d['options_created']}건 / "
                        f"중복 제외 {d['products_skipped'] + d['options_skipped']}건"
                    )
                ))
            if only != 'deposit':
                s = update_saving_products()
                self.stdout.write(self.style.SUCCESS(
                    (
                        f"[적금] 신규 상품 {s['products_created']}건 / "
                        f"신규 옵션 {s['options_created']}건 / "
                        f"중복 제외 {s['products_skipped'] + s['options_skipped']}건"
                    )
                ))
        except FinlifeAPIError as e:
            raise CommandError(f'API 오류: {e}')
        except Exception as e:
            raise CommandError(f'갱신 실패: {e}')
