lines = open('frontend/index.html', 'r', encoding='utf-8').readlines()
nuevo = [
    '  let _ultimoTotal = 0;\n',
    '  wsInterval = setInterval(async () => {\n',
    '    try {\n',
    '      const res = await fetch(\/lotes?limit=1);\n',
    '      if(res.ok) {\n',
    "        dot.classList.add('connected');\n",
    '        const data = await res.json();\n',
    '        const nuevoTotal = Array.isArray(data) ? data.length : 0;\n',
    '        if(nuevoTotal !== _ultimoTotal) {\n',
    '          _ultimoTotal = nuevoTotal;\n',
    '          await cargarDatos();\n',
    '        }\n',
    '      }\n',
    '    } catch {\n',
    "        dot.classList.remove('connected');\n",
    '    }\n',
    '  }, 60000);\n',
]
lines[399:410] = nuevo
open('frontend/index.html', 'w', encoding='utf-8').write(''.join(lines))
print('OK aplicado')
