import json

from django.db import migrations, models


def normalizar_materias(apps, schema_editor):
    # Garantiza que el texto existente sea una lista JSON válida antes de convertir la columna
    Maestros = apps.get_model('app_escolar_backend', 'Maestros')
    for maestro in Maestros.objects.all():
        try:
            valor = json.loads(maestro.materias_array)
            if not isinstance(valor, list):
                maestro.materias_array = '[]'
                maestro.save(update_fields=['materias_array'])
        except (TypeError, ValueError):
            maestro.materias_array = '[]'
            maestro.save(update_fields=['materias_array'])


class Migration(migrations.Migration):

    dependencies = [
        ('app_escolar_backend', '0006_administradores_password_alumnos_password_and_more'),
    ]

    operations = [
        migrations.RunPython(normalizar_materias, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='maestros',
            name='materias_array',
            field=models.JSONField(blank=True, default=list),
        ),
    ]
