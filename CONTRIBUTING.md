# Cómo contribuir

¡Gracias por querer ayudar! Cualquier aporte suma: avisar de un error, mejorar la documentación o escribir código.

## Reportar un problema

Abrí un *issue* que diga qué hiciste, qué esperabas y qué pasó. Si es un CDC o un QR que el SIFEN rechazó, incluí el mensaje de error, pero **nunca publiques tu CSC ni tu certificado**.

## Proponer cambios

1. Hacé un fork y creá una rama: `git checkout -b mi-mejora`
2. Instalá en modo desarrollo: `pip install -e . pytest`
3. Escribí el cambio **con sus tests**
4. Corré `pytest` y verificá que todo pase
5. Abrí un Pull Request explicando el porqué del cambio

## Criterios

- Sin dependencias externas en el núcleo.
- Nombres y documentación en español, igual que el Manual Técnico.
- Cada regla del SIFEN debe tener un test, idealmente con el ejemplo oficial.
