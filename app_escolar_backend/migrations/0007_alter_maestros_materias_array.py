import json

from django.db import migrations, models


def convertir_materias_db(apps, schema_editor):
    # En PostgreSQL, convertir text -> jsonb requiere casteo explícito con USING
    if schema_editor.connection.vendor == 'postgresql':
        schema_editor.execute(
            """
            UPDATE app_escolar_backend_maestros
            SET materias_array = '[]'
            WHERE materias_array IS NULL OR btrim(materias_array) = '';
            """
        )
        schema_editor.execute(
            """
            ALTER TABLE app_escolar_backend_maestros
            ALTER COLUMN materias_array TYPE jsonb
            USING materias_array::jsonb;
            """
        )
        schema_editor.execute(
            """
            ALTER TABLE app_escolar_backend_maestros
            ALTER COLUMN materias_array SET DEFAULT '[]'::jsonb;
            """
        )
        schema_editor.execute(
            """
            ALTER TABLE app_escolar_backend_maestros
            ALTER COLUMN materias_array SET NOT NULL;
            """
        )
        return

    # Para MySQL / SQLite, normalizar antes de alterar la columna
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

    old_field = models.TextField(blank=True, null=True)
    old_field.set_attributes_from_name('materias_array')
    new_field = models.JSONField(blank=True, default=list)
    new_field.set_attributes_from_name('materias_array')
    schema_editor.alter_field(Maestros, old_field, new_field)


class Migration(migrations.Migration):

    dependencies = [
        ('app_escolar_backend', '0006_administradores_password_alumnos_password_and_more'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(convertir_materias_db, migrations.RunPython.noop),
            ],
            state_operations=[
                migrations.AlterField(
                    model_name='maestros',
                    name='materias_array',
                    field=models.JSONField(blank=True, default=list),
                ),
            ],
        ),
    ]
