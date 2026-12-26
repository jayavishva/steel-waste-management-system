from django.db import models
from django.contrib.auth.models import User


class WasteRecord(models.Model):
    MATERIAL_CHOICES = [
        ('Iron Ore',    'Iron Ore'),
        ('Coal',        'Coal'),
        ('Limestone',   'Limestone'),
        ('Steel Scrap', 'Steel Scrap'),
        ('Coke',        'Coke'),
    ]
    PROCESS_CHOICES = [
        ('Melting', 'Melting'),
        ('Casting', 'Casting'),
        ('Rolling', 'Rolling'),
        ('Heating', 'Heating'),
        ('Cutting', 'Cutting'),
    ]
    WASTE_TYPE_CHOICES = [
        ('Slag',        'Slag'),
        ('Dust',        'Dust'),
        ('Scale',       'Scale'),
        ('Metal Scrap', 'Metal Scrap'),
        ('Ash',         'Ash'),
    ]

    user                 = models.ForeignKey(User, on_delete=models.CASCADE,
                                             related_name='waste_records')
    raw_material         = models.CharField(max_length=100, choices=MATERIAL_CHOICES)
    production_process   = models.CharField(max_length=100, choices=PROCESS_CHOICES)
    material_quantity_kg = models.FloatField()
    temperature_c        = models.FloatField()
    production_time_hr   = models.FloatField()
    waste_type           = models.CharField(max_length=100, choices=WASTE_TYPE_CHOICES)
    waste_quantity_kg    = models.FloatField()
    hazardous            = models.BooleanField(default=False)
    recyclable           = models.BooleanField(default=False)
    predicted_strategy   = models.CharField(max_length=50, blank=True)
    confidence           = models.FloatField(default=0.0)
    action_taken         = models.TextField(blank=True)
    created_at           = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.user.username}] {self.raw_material} | {self.production_process} → {self.predicted_strategy}"
