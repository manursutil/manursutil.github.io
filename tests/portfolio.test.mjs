import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, readdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import { runInNewContext } from "node:vm";

const root = fileURLToPath(new URL("../", import.meta.url));
const html = (dir) => readdirSync(join(root, dir)).filter((f) => f.endsWith(".html")).map((f) => join(dir, f));
const pages = [...html("."), ...html("en")];
const read = (file) => readFileSync(join(root, file), "utf8");

test("hay once páginas por idioma y siguen las direcciones de antes", () => {
  assert.equal(pages.length, 22);
  for (const page of ["index", "sobre-mi", "experiencia", "habilidades", "contacto", "snake-ai", "deploykit", "pulso-lanzarote"]) {
    assert.ok(pages.includes(`${page}.html`), page);
  }
});

test("el HTML corresponde a src/content.py (si falla: python3 src/build.py)", () => {
  const out = mkdtempSync(join(tmpdir(), "portfolio-"));
  try {
    execFileSync("python3", [join(root, "src/build.py"), out]);
    for (const page of pages) assert.equal(read(page), readFileSync(join(out, page), "utf8"), page);
  } finally {
    rmSync(out, { recursive: true });
  }
});

test("los enlaces e imágenes internos existen", () => {
  for (const page of pages) {
    const source = read(page);
    for (const [, ref] of source.matchAll(/(?:href|src|srcset)="([^"]+)"/g)) {
      if (/^(https?:|mailto:)/.test(ref)) continue;
      const [file, id] = ref.split("#");
      const target = file ? normalize(join(dirname(page), file)) : page;
      assert.ok(existsSync(join(root, target)), `${page} -> ${ref}`);
      if (id) assert.match(read(target), new RegExp(`id="${id}"`), `${page} -> ${ref}`);
    }
    assert.doesNotMatch(source, /@@|\[\[|\{\{/, page);
  }
});

test("cada página tiene idioma, un h1 y enlace a su versión en el otro idioma", () => {
  for (const page of pages) {
    const source = read(page);
    const lang = page.startsWith("en") ? "en" : "es";
    const other = lang === "en" ? "es" : "en";
    assert.match(source, new RegExp(`<html lang="${lang}">`), page);
    assert.equal(source.match(/<h1>/g).length, 1, page);
    const [, href] = source.match(new RegExp(`data-lang="${other}" href="([^"]+)"`));
    const back = read(normalize(join(dirname(page), href))).match(new RegExp(`data-lang="${lang}" href="([^"]+)"`))[1];
    assert.equal(normalize(join(dirname(page), dirname(href), back)), page, page);
  }
});

const script = read("script.js");
const fechas = (lang, day) => runInNewContext(`${script}\nfechas(lang, new Date(day + "T12:00"))`, {
  lang, day, localStorage: {},
  document: { documentElement: { lang }, lastModified: "12/30/2026 12:00:00", querySelectorAll: () => [] },
});

test("los estudios cambian solos con la fecha", () => {
  assert.match(fechas("es", "2027-01-30").uoc, /cuarto/);
  assert.match(fechas("es", "2027-01-31").uoc, /quinto/);
  assert.match(fechas("en", "2028-10-01").uoc, /eighth/);
  assert.equal(fechas("es", "2029-02-01").uoc, "");
  assert.match(fechas("es", "2027-05-31").daw, /último curso/);
  assert.match(fechas("es", "2027-06-01").daw, /Lo terminé en mayo de 2027/);
  assert.equal(fechas("en", "2027-06-01").dawAnos, "2025 to 2027");
  assert.equal(fechas("es", "2027-01-01").actualizado, "30 de diciembre de 2026");
});

test("el texto de partida coincide con el que calcula script.js", () => {
  for (const [lang, files] of [["es", ["index.html", "experiencia.html"]], ["en", ["en/index.html", "en/experience.html"]]]) {
    const values = fechas(lang, "2026-12-30");
    for (const file of files) {
      for (const [, key, text] of read(file).matchAll(/data-fecha="(\w+)">([^<]+)</g)) assert.equal(text, values[key], `${file} ${key}`);
    }
  }
});
