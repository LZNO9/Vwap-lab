# VWAP Lab

Laboratorio para analizar el registro de cruces de tus alertas VWAP spot:
cruces del VWAP y de las bandas ±1,00 en tus 16 instrumentos, con velas
de 1 minuto. Sin servidor ni cuentas: tus datos se quedan en tu navegador.

## Qué hace

- **Importar CSV** arrastrando y soltando el registro de cruces
  (`registro_operaciones_vwap_spot.csv`) o variantes con columnas
  equivalentes en español o inglés. Sin duplicados al reimportar.
- **Datos de ejemplo** generados para probarlo sin archivo.
- **Resumen**: cruces totales, % de calidad A/B/C, minutos medios y
  mediana hasta el paso por VWAP, pendientes de veredicto.
- **Ranking** por instrumento y por nivel (VWAP, banda +1, banda −1) y
  dirección compra/venta, con aviso de muestra pequeña.
- **Mapa de calor por hora** del día en CET: dónde se concentra la
  calidad A y dónde manda el ruido.
- **Evolución diaria** de cruces y calidad A.
- **Filtro de ruido recomendado**: combinaciones
  instrumento + nivel + franja horaria que concentran calidad A, con
  muestra mínima de 15 cruces juzgados, y las combinaciones peores.
- **Exportar resumen** en Markdown.

La calidad A/B/C viene del registro: A llegó al VWAP rápido y limpio,
B intermedio, C lento o con excursión adversa. VWAP Lab lee y compara;
no da señales ni recomendaciones de operar.

## Estrategia

En [`estrategia/`](estrategia/) está la investigación en papel que usa
este registro: plan por fases, travesía banda a banda, lotes parciales,
redefinición de la calidad A/B/C y el simulador de la Fase 0. Es
investigación, no consejo de inversión.

## Formato esperado

```csv
id,fecha_hora_cet,instrumento,nivel,direccion,precio,vwap,banda_mas1,banda_menos1,minutos_al_vwap,mfe_pips,mae_pips,calidad
```

Hay un ejemplo en `examples/registro-ejemplo.csv` con ese formato y
datos simulados.

## Publicarlo en GitHub Pages

1. Crea un repositorio público nuevo, por ejemplo `vwap-lab`.
2. Sube el contenido de esta carpeta a la rama `main`.
3. En el repositorio: **Settings → Pages → Branch `main`**, carpeta raíz.
4. Comparte `https://TU-USUARIO.github.io/vwap-lab/`.

## Estructura

```
index.html          página y vistas
css/styles.css      tema oscuro premium violeta/cian, verde/rojo neón
js/importer.js      importador CSV y datos de ejemplo
js/stats.js         estadísticas puras (testeables)
js/charts.js        gráficos canvas propios
js/app.js           aplicación y render
examples/           CSV de ejemplo
```

Vanilla JS, sin frameworks ni CDN: funciona sin conexión una vez cargado.

## Privacidad

El CSV importado se guarda solo en el `localStorage` de tu navegador.
Nada se sube a ningún servidor. El botón «Borrar datos» lo elimina.

## Licencia

MIT. Ver `LICENSE`.
