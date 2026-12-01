const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage();
  await pg.goto('file://' + path.join(__dirname, '_completo.html')); await pg.waitForTimeout(500);
  await pg.pdf({ path: path.join(__dirname, 'Material_suplementario_S2_metodos_y_codigo.pdf'), format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: "<div style='font-family:Roboto;font-size:7pt;width:100%;text-align:center;color:#888'>Material suplementario S2 · <span class='pageNumber'></span> / <span class='totalPages'></span></div>",
    margin: { top: '16mm', bottom: '16mm', left: '15mm', right: '15mm' } });
  await b.close();
})();
