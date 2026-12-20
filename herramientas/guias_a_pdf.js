// Crea los PDF de todas las guías de un proyecto, en la versión indicada, con el mismo sistema de la
// plataforma (servidor/pdf.js: guías en blanco, sin respuestas ni notas del docente, impresas con Edge).
// Uso: node herramientas/guias_a_pdf.js <proyecto> <versión o ""> "<carpeta de salida>"
//   ej. node herramientas/guias_a_pdf.js banda-clasificadora practica "C:\...\Banda clasificadora\Guías"
const fs = require('fs');
const path = require('path');
const { obtenerProyecto, obtenerGuia, guiasDeVersion } = require('../servidor/contenido');
const { pdfDeGuia } = require('../servidor/pdf');

// Quita los caracteres que Windows no acepta en un nombre de archivo
const nombreSeguro = (texto) => texto.replace(/[\\/:*?"<>|]/g, '-').replace(/\s+/g, ' ').trim();

async function main() {
  const [proyectoId, version = '', salida] = process.argv.slice(2);
  const proyecto = obtenerProyecto(proyectoId);
  if (!proyecto || !salida) {
    console.error('Uso: node herramientas/guias_a_pdf.js <proyecto> <versión o ""> "<carpeta de salida>"');
    process.exit(1);
  }
  const datosVersion = proyecto.versiones.find((v) => v.id === version) || proyecto.versiones[0];
  const nombreVersion = datosVersion ? datosVersion.nombre : '';
  fs.mkdirSync(salida, { recursive: true });

  for (const info of guiasDeVersion(proyecto, version)) {
    const guia = obtenerGuia(proyecto.id, info.numero, version);
    if (!guia) continue;  // guía sin contenido todavía
    const archivo = await pdfDeGuia({ proyecto, guia, nombreVersion });
    const nombre = nombreSeguro(`Guía ${String(info.numero).padStart(2, '0')} - ${guia.titulo}.pdf`);
    fs.copyFileSync(archivo, path.join(salida, nombre));
    console.log(`  ${nombre}`);
  }
}

main().catch((error) => { console.error(error.message); process.exit(1); });
