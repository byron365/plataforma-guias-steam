// ============================================================
// Contenido: lee los proyectos y guías de la carpeta contenido/
// ------------------------------------------------------------
// contenido/<proyecto>/proyecto.json   datos del proyecto
// contenido/<proyecto>/guia-01.md ...  una guía por archivo
// contenido/<proyecto>/imagenes/       imágenes (IMAGEN_1.3.png, portada.jpg...)
//
// Los archivos se vuelven a leer solos cuando cambian: no hace falta
// reiniciar el servidor después de editar una guía.
// ============================================================
const fs = require('fs');
const path = require('path');
const { RUTAS } = require('./config');
const { procesarGuia } = require('./markdown');

const ID_VALIDO = /^[a-z0-9-]+$/;
const ID_VERSION = /^[a-z0-9-]+$/; // nombre de una versión de guías (en el archivo: guia-02.ID.md)
const EXTENSIONES_IMAGEN = ['.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg'];
// Archivos que los estudiantes pueden descargar desde una guía (carpeta archivos/ del proyecto)
const EXTENSIONES_ARCHIVO = ['.blend', '.stl', '.obj', '.ino', '.pdf', '.zip', '.txt', '.csv', '.png', '.jpg', '.jpeg'];

function carpetaProyecto(id) {
  if (!ID_VALIDO.test(id)) return null;
  return path.join(RUTAS.contenido, id);
}

function fechaModificacion(ruta) {
  try { return fs.statSync(ruta).mtimeMs; } catch { return 0; }
}

// Título de la guía si proyecto.json no lo trae: "titulo:" del encabezado --- o el primer "# ..."
function tituloDesdeArchivo(ruta) {
  try {
    const texto = fs.readFileSync(ruta, 'utf8');
    const delEncabezado = texto.match(/^---\r?\n[\s\S]*?^titulo\s*:\s*(.+?)\s*$/m);
    // Sin las comillas de YAML: titulo: 'La app (2): órdenes' → La app (2): órdenes
    if (delEncabezado) return delEncabezado[1].replace(/^(['"])(.*)\1$/, '$2');
    const m = texto.match(/^#\s+(.+)$/m);
    return m ? m[1].trim() : null;
  } catch { return null; }
}

// Tipo de la guía, del encabezado --- ("tipo: armado" = práctica de armado de circuito; se ve con otro color).
// Sin "tipo:", la guía es de las normales (teórico-prácticas).
function tipoDesdeArchivo(ruta) {
  return campoDesdeArchivo(ruta, 'tipo').toLowerCase();
}

// Un campo del encabezado --- de la guía ("" si no lo tiene)
function campoDesdeArchivo(ruta, campo) {
  try {
    const m = fs.readFileSync(ruta, 'utf8').match(/^---\r?\n([\s\S]*?)\r?\n---/);
    const valor = m && m[1].match(new RegExp(`^${campo}\\s*:\\s*(.+?)\\s*$`, 'm'));
    return valor ? valor[1] : '';
  } catch { return ''; }
}

// Lista de proyectos (lee todos los proyecto.json)
function listarProyectos() {
  if (!fs.existsSync(RUTAS.contenido)) return [];
  return fs.readdirSync(RUTAS.contenido, { withFileTypes: true })
    .filter((d) => d.isDirectory() && ID_VALIDO.test(d.name))
    .map((d) => obtenerProyecto(d.name))
    .filter(Boolean)
    .sort((a, b) => (a.orden ?? 99) - (b.orden ?? 99) || a.nombre.localeCompare(b.nombre, 'es'));
}

function obtenerProyecto(id) {
  const carpeta = carpetaProyecto(id);
  if (!carpeta) return null;
  const archivo = path.join(carpeta, 'proyecto.json');
  if (!fs.existsSync(archivo)) return null;

  let datos;
  try {
    datos = JSON.parse(fs.readFileSync(archivo, 'utf8'));
  } catch (error) {
    console.error(`✖  No se pudo leer ${archivo}: ${error.message}`);
    return null;
  }

  // Versiones de las guías (por ejemplo Blender y Tinkercad). La primera es la normal.
  // "base" (opcional): versión que se usa en las guías que no tienen archivo propio
  // (por ejemplo "doble" se basa en "tinkercad").
  // "guias" (opcional): números de las guías que tiene la versión, para un curso más corto
  // (por ejemplo [1, 2, 3, 4, 5, 6]); sin "guias", la versión tiene todas las del proyecto.
  const versiones = (Array.isArray(datos.versiones) ? datos.versiones : [])
    .filter((v) => v && ID_VERSION.test(String(v.id)))
    .map((v) => ({
      id: String(v.id),
      nombre: String(v.nombre || v.id),
      base: v.base && ID_VERSION.test(String(v.base)) ? String(v.base) : '',
      guias: Array.isArray(v.guias) ? v.guias.map(Number).filter((n) => n > 0) : null,
    }));

  const guias = (datos.guias || []).map((g, i) => {
    const numero = Number(g.numero) || Number(g.guia) || i + 1;
    const nombreArchivo = g.archivo || `guia-${String(numero).padStart(2, '0')}.md`;
    const ruta = path.join(carpeta, path.basename(nombreArchivo));
    const existe = fs.existsSync(ruta);
    // Versiones que tienen su propio archivo (guia-02.tinkercad.md); las demás usan el normal
    const conArchivo = versiones.filter((v) => fs.existsSync(rutaDeVersion(ruta, v.id)));
    return {
      numero,
      archivo: path.basename(nombreArchivo),
      versiones: conArchivo.map((v) => v.id),
      // Título de cada versión (del encabezado de su archivo), para las listas de guías
      titulosVersion: Object.fromEntries(conArchivo.map((v) => [v.id, tituloDesdeArchivo(rutaDeVersion(ruta, v.id))]).filter(([, t]) => t)),
      // Tipo de cada versión (de su encabezado) y el del archivo normal
      tiposVersion: Object.fromEntries(conArchivo.map((v) => [v.id, tipoDesdeArchivo(rutaDeVersion(ruta, v.id))])),
      tipo: existe ? tipoDesdeArchivo(ruta) : '',
      // Sesión de cada versión ("sesion:" de su encabezado), si la trae; si no, la de proyecto.json
      sesionesVersion: Object.fromEntries(conArchivo.map((v) => [v.id, campoDesdeArchivo(rutaDeVersion(ruta, v.id), 'sesion')]).filter(([, s]) => s)),
      titulo: g.titulo || (existe && tituloDesdeArchivo(ruta)) || `Guía ${numero}`,
      sabado: Number(g.sabado) || null,
      sesion: g.sesion || '',
      existe,
    };
  });

  const imagen = datos.imagen ? buscarArchivoImagen(id, datos.imagen) : null;
  return {
    id,
    nombre: datos.nombre || id,
    nivel: datos.nivel || '',
    descripcion: datos.descripcion || '',
    color: datos.color || '#0284C7',
    orden: datos.orden,
    // Cada parte de la guía se muestra paso por paso; "pasoAPaso": false en proyecto.json lo apaga
    pasoAPaso: datos.pasoAPaso !== false,
    versiones,
    imagen: imagen ? `/imagenes/${id}/${encodeURIComponent(imagen)}` : null,
    guias,
    // Piezas 3D para "Descargas": carpeta dentro de ..\STL y, por versión, las piezas que no usa
    // ({ "carpeta": "Puente levadizo - STL para imprimir", "quitar": { "practica": ["…"] } })
    stl: datos.stl && typeof datos.stl.carpeta === 'string'
      ? { carpeta: datos.stl.carpeta, quitar: datos.stl.quitar && typeof datos.stl.quitar === 'object' ? datos.stl.quitar : {} }
      : null,
    // App para Android en "Descargas": carpeta dentro de ..\Apps y las versiones que la reciben
    // ({ "carpeta": "Robot con mando - App", "versiones": ["app"] }; sin "versiones", todas)
    app: datos.app && typeof datos.app.carpeta === 'string'
      ? { carpeta: datos.app.carpeta, versiones: Array.isArray(datos.app.versiones) ? datos.app.versiones : null }
      : null,
    // Programas finales de Arduino en "Descargas": carpeta dentro de ..\Códigos finales y, por versión, sus programas
    // ({ "carpeta": "Mini fútbol", "versiones": { "practica": ["futbol_marcador"] } })
    codigos: datos.codigos && typeof datos.codigos.carpeta === 'string'
      ? { carpeta: datos.codigos.carpeta, versiones: datos.codigos.versiones && typeof datos.codigos.versiones === 'object' ? datos.codigos.versiones : {} }
      : null,
  };
}

// ¿Existe este archivo en imagenes/? Devuelve el nombre real del archivo o null
function buscarArchivoImagen(proyectoId, nombre) {
  const carpeta = carpetaProyecto(proyectoId);
  if (!carpeta) return null;
  const ruta = path.join(carpeta, 'imagenes', path.basename(nombre));
  return fs.existsSync(ruta) ? path.basename(nombre) : null;
}

// Busca IMAGEN_4.3.png / IMAGEN 4.3.jpg / imagen_4.3.webp...
function buscarImagenPorCodigo(proyectoId, codigo) {
  const carpeta = path.join(carpetaProyecto(proyectoId), 'imagenes');
  if (!fs.existsSync(carpeta)) return null;
  const buscado = `IMAGEN_${codigo}`.toUpperCase();
  const archivo = fs.readdirSync(carpeta).find((nombre) => {
    const ext = path.extname(nombre).toLowerCase();
    if (!EXTENSIONES_IMAGEN.includes(ext)) return false;
    const base = nombre.slice(0, -ext.length).replace(/[\s_-]+/g, '_').toUpperCase();
    return base === buscado;
  });
  return archivo ? `/imagenes/${proyectoId}/${encodeURIComponent(archivo)}` : null;
}

// Archivo para descargar en archivos/: { url, tamano } o null si no existe
function buscarArchivoDescarga(proyectoId, nombre) {
  const carpeta = carpetaProyecto(proyectoId);
  if (!carpeta) return null;
  const limpio = path.basename(String(nombre || ''));
  if (!EXTENSIONES_ARCHIVO.includes(path.extname(limpio).toLowerCase())) return null;
  const ruta = path.join(carpeta, 'archivos', limpio);
  if (!fs.existsSync(ruta)) return null;
  return { url: `/archivos/${proyectoId}/${encodeURIComponent(limpio)}`, tamano: fs.statSync(ruta).size };
}

// Guías ya procesadas, para no leerlas en cada visita
const cache = new Map();

// "guia-02.md" + "tinkercad" → "guia-02.tinkercad.md"
function rutaDeVersion(ruta, version) {
  return ruta.replace(/\.md$/i, `.${version}.md`);
}

// Versión del equipo seguida de sus bases, en orden: "doble-practica" → ["doble-practica", "doble", "tinkercad"].
// Se detiene si una base se repite, para no quedar en un ciclo.
function cadenaDeVersiones(proyecto, version) {
  const cadena = [];
  let actual = version;
  while (actual && !cadena.includes(actual)) {
    cadena.push(actual);
    const datos = proyecto.versiones.find((v) => v.id === actual);
    actual = datos ? datos.base : '';
  }
  return cadena;
}

// version: la que usa el equipo ("" o la primera = la normal). Si la guía no tiene archivo de esa versión,
// se usa el de su versión base (o la base de la base) y, si ninguna tiene, el normal.
function obtenerGuia(proyectoId, numero, version = '') {
  const proyecto = obtenerProyecto(proyectoId);
  if (!proyecto) return null;
  const info = proyecto.guias.find((g) => g.numero === numero);
  if (!info || !info.existe) return null;

  const carpeta = carpetaProyecto(proyectoId);
  const usada = cadenaDeVersiones(proyecto, version).find((v) => info.versiones.includes(v)) || '';
  const usaVersion = Boolean(usada);
  const ruta = usaVersion ? rutaDeVersion(path.join(carpeta, info.archivo), usada) : path.join(carpeta, info.archivo);
  // Si cambia la guía o se agrega una imagen, se vuelve a procesar
  const firma = `${fechaModificacion(ruta)}-${fechaModificacion(path.join(carpeta, 'imagenes'))}-${fechaModificacion(path.join(carpeta, 'archivos'))}`;
  const clave = `${proyectoId}/${numero}/${usada}`;
  const guardada = cache.get(clave);
  if (guardada && guardada.firma === firma) return guardada.guia;

  const guia = procesarGuia(fs.readFileSync(ruta, 'utf8'), {
    numero,
    buscarImagen: (codigo) => buscarImagenPorCodigo(proyectoId, codigo),
    buscarArchivo: (nombre) => buscarArchivoDescarga(proyectoId, nombre),
  });
  guia.numero = numero;
  guia.titulo = info.titulo !== `Guía ${numero}` ? info.titulo : guia.titulo;
  // Una versión puede traer su propio título en el encabezado (ej. "Del papel a Tinkercad")
  if (usaVersion && guia.datos.titulo) guia.titulo = guia.datos.titulo;
  guia.sabado = info.sabado || guia.datos.sabado || null;
  // La sesión del archivo de la versión manda (la de proyecto.json es la de la versión normal)
  guia.sesion = (usaVersion && guia.datos.sesion) || info.sesion || guia.datos.sesion || '';
  guia.version = usada;
  guia.tipo = String(guia.datos.tipo || '').toLowerCase();   // "armado": práctica de armado de circuito
  cache.set(clave, { firma, guia });
  return guia;
}

// Guías que ve un equipo según su versión: solo las de la versión (si tiene lista "guias")
// y con el título del archivo de esa versión o de su base.
function guiasDeVersion(proyecto, version = '') {
  const datosVersion = proyecto.versiones.find((v) => v.id === version);
  if (!datosVersion) return proyecto.guias;
  const lista = datosVersion.guias;
  return proyecto.guias
    .filter((g) => !lista || lista.includes(g.numero))
    .map((g) => {
      const usada = cadenaDeVersiones(proyecto, version).find((v) => g.titulosVersion[v]);
      // El tipo sale del mismo archivo que se va a mostrar (el de la versión, el de su base o el normal)
      const conTipo = cadenaDeVersiones(proyecto, version).find((v) => v in g.tiposVersion);
      const tipo = conTipo ? g.tiposVersion[conTipo] : g.tipo;
      const conSesion = cadenaDeVersiones(proyecto, version).find((v) => g.sesionesVersion[v]);
      const sesion = conSesion ? g.sesionesVersion[conSesion] : g.sesion;
      return usada ? { ...g, titulo: g.titulosVersion[usada], tipo, sesion } : { ...g, tipo, sesion };
    });
}

// Crea la carpeta de un proyecto nuevo con su proyecto.json y la carpeta imagenes/.
// Las guías (.md) las agrega el docente después. Devuelve el id del proyecto.
function crearProyecto({ nombre, nivel, descripcion, totalGuias }) {
  const id = String(nombre).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 50);
  if (!id) throw new Error('El nombre del proyecto no es válido.');
  const carpeta = path.join(RUTAS.contenido, id);
  if (fs.existsSync(carpeta)) throw new Error(`Ya existe la carpeta contenido/${id}.`);

  const guias = [];
  for (let n = 1; n <= totalGuias; n++) {
    guias.push({ numero: n, archivo: `guia-${String(n).padStart(2, '0')}.md` });
  }
  fs.mkdirSync(path.join(carpeta, 'imagenes'), { recursive: true });
  fs.writeFileSync(path.join(carpeta, 'proyecto.json'), `${JSON.stringify({
    nombre, nivel, descripcion, color: '#0284C7', imagen: 'portada.jpg', guias,
  }, null, 2)}\n`, 'utf8');
  return id;
}

module.exports = { crearProyecto, listarProyectos, obtenerProyecto, obtenerGuia, guiasDeVersion, carpetaProyecto, EXTENSIONES_IMAGEN, EXTENSIONES_ARCHIVO, ID_VALIDO };
