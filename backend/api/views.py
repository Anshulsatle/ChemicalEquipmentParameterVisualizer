from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import DatasetUpload, Equipment
from .serializers import DatasetUploadSerializer, EquipmentSerializer
import pandas as pd
from django.db.models import Avg, Count

from reportlab.pdfgen import canvas
from django.http import HttpResponse
import io

class DatasetUploadViewSet(viewsets.ModelViewSet):
    queryset = DatasetUpload.objects.all().order_by('-uploaded_at')
    serializer_class = DatasetUploadSerializer

    def create(self, request, *args, **kwargs):
        file = request.FILES.get('file')
        if not file:
            return Response({'error': 'No file uploaded'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Read CSV
            df = pd.read_csv(file)
            
            # Create Dataset Record
            dataset = DatasetUpload.objects.create(file_name=file.name)
            
            # Prepare Equipment objects
            equipments = []
            for _, row in df.iterrows():
                equipments.append(Equipment(
                    dataset=dataset,
                    equipment_name=row.get('Equipment Name', 'Unknown'),
                    equipment_type=row.get('Type', 'Unknown'),
                    flowrate=pd.to_numeric(row.get('Flowrate', 0), errors='coerce'),
                    pressure=pd.to_numeric(row.get('Pressure', 0), errors='coerce'),
                    temperature=pd.to_numeric(row.get('Temperature', 0), errors='coerce')
                ))
            
            Equipment.objects.bulk_create(equipments)

            # Generate Summary
            summary = {
                'total_count': len(df),
                'avg_flowrate': df['Flowrate'].mean() if 'Flowrate' in df else 0,
                'avg_pressure': df['Pressure'].mean() if 'Pressure' in df else 0,
                'avg_temperature': df['Temperature'].mean() if 'Temperature' in df else 0,
                'type_distribution': df['Type'].value_counts().to_dict() if 'Type' in df else {}
            }

            # Enforce History Limit (Keep last 5)
            ids_to_keep = DatasetUpload.objects.order_by('-uploaded_at').values_list('id', flat=True)[:5]
            DatasetUpload.objects.exclude(id__in=ids_to_keep).delete()

            serializer = self.get_serializer(dataset)
            equipment_serializer = EquipmentSerializer(dataset.equipments.all(), many=True)
            return Response({
                'dataset': serializer.data,
                'summary': summary,
                'data': equipment_serializer.data
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        dataset = self.get_object()
        equipments = dataset.equipments.all()
        
        stats = equipments.aggregate(
            avg_flowrate=Avg('flowrate'),
            avg_pressure=Avg('pressure'),
            avg_temperature=Avg('temperature'),
            total_count=Count('id')
        )
        
        dist = equipments.values('equipment_type').annotate(count=Count('id'))
        distribution = {item['equipment_type']: item['count'] for item in dist}
        
        return Response({
            'total_count': stats['total_count'],
            'avg_flowrate': stats['avg_flowrate'],
            'avg_pressure': stats['avg_pressure'],
            'avg_temperature': stats['avg_temperature'],
            'type_distribution': distribution
        })

    @action(detail=True, methods=['get'])
    def data(self, request, pk=None):
        dataset = self.get_object()
        equipments = dataset.equipments.all()
        serializer = EquipmentSerializer(equipments, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def report(self, request, pk=None):
        dataset = self.get_object()
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer)
        
        p.drawString(100, 800, f"Equipment Report: {dataset.file_name}")
        p.drawString(100, 780, f"Uploaded At: {dataset.uploaded_at}")
        
        y = 750
        equipments = dataset.equipments.all()[:50] # Limit to 50 for report to fit reasonable pages
        
        p.drawString(50, y, "Name | Type | Flowrate | Pressure | Temperature")
        y -= 20
        
        for eq in equipments:
            line = f"{eq.equipment_name} | {eq.equipment_type} | {eq.flowrate} | {eq.pressure} | {eq.temperature}"
            p.drawString(50, y, line)
            y -= 15
            if y < 50:
                p.showPage()
                y = 800
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf')
