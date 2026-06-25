from django.db import models


class CommodityPrice(models.Model):
    """금/은 일별 종가 (Gold_prices.xlsx / Silver_prices.xlsx 적재)"""
    ASSET_CHOICES = [('gold', '금'), ('silver', '은')]

    asset_type = models.CharField(max_length=10, choices=ASSET_CHOICES)
    date = models.DateField()
    price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = ('asset_type', 'date')
        indexes = [models.Index(fields=['asset_type', 'date'])]
        ordering = ['date']

    def __str__(self):
        return f"{self.asset_type} {self.date} {self.price}"
