from django.db import models

class DatasetUpload(models.Model):
    uploaded_at = models.DateTimeField(auto_now_add=True)
    file_name = models.CharField(max_length=255)
    
    def __str__(self):
        return self.file_name

class Equipment(models.Model):
    dataset = models.ForeignKey(DatasetUpload, on_delete=models.CASCADE, related_name='equipments')
    equipment_name = models.CharField(max_length=255)
    equipment_type = models.CharField(max_length=255)
    flowrate = models.FloatField()
    pressure = models.FloatField()
    temperature = models.FloatField()

    def __str__(self):
        return f"{self.equipment_name} ({self.equipment_type})"
