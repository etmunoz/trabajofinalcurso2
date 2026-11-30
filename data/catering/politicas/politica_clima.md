<!--encabezado-grupo-->
> **Archivo:** `data/catering/politicas/politica_clima.md`
> **Objetivo:** Política de clima del servicio (umbrales C1–C8): fuente del RAG y de `reglas.aplicar_reglas_clima`.
> **Proyecto:** Trabajo Final Curso 2 — "Catering Sabores de Chile".
> **Grupo del curso:** Fabio Durán - Gustavo Reyes - Ezequiel Muñoz
> **Creación:** 20261130 · **Última modificación:** 20261130
<!--/encabezado-grupo-->
# Política de clima del servicio de catering

Las reglas de clima solo se aplican a eventos **al aire libre** (o con una parte al aire libre, como un
cóctel en un jardín). Para eventos **bajo techo** no se consulta el clima. El pronóstico lo entrega el
agente meteorología (Chile, 7 días) o el servicio Meteosource vía MCP (Mendoza). Nunca se inventa.

- **C1 · Lluvia:** con 5 mm o más, probabilidad de 60 % o más, o condición de lluvia, chubascos o tormenta,
  la **carpa es obligatoria** y se cobra; se sugiere menú caliente (cazuela, ají de gallina, sopa wantán) y el
  traslado va con vajilla cubierta.
- **C2 · Posible lluvia:** entre 1 y 4,9 mm o probabilidad entre 30 % y 59 %: carpa **recomendada**, como
  línea opcional que no suma al total salvo que el cliente la acepte.
- **C3 · Calor:** máxima de 30 °C o más: toldo o sombra, bebestibles × 1,5 (chicha morada, mote con huesillo)
  y los platos sensibles al calor solo con **estación refrigerada**.
- **C4 · Calor extremo:** máxima de 33 °C o más: además de C3, **no se sirve pescado crudo** (ceviche) al aire
  libre; se proponen sustitutos (chapsui de verduras, ensalada chilena).
- **C5 · Frío nocturno:** mínima de 8 °C o menos en un evento de noche: estufas exteriores (una cada 20
  personas), menú y bebida calientes.
- **C6 · Viento:** 40 km/h o más: no sirve la carpa liviana; carpa estructural o traslado bajo techo; sin velas
  ni manteles sueltos.
- **C7 · Sin pronóstico:** si el evento es en más de 7 días o el especialista falla, no hay ajustes
  automáticos: carpa y estufas quedan como **líneas opcionales** y se avisa "recotizar el clima" cuando falten
  7 días o menos.
- **C8 · Clima favorable:** sin condición extrema, no hay ajustes.

Las reglas se combinan (por ejemplo C1 + C5 en una noche lluviosa de invierno). C4 incluye C3.
