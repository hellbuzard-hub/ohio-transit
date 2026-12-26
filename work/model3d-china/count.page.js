// Counts the triangles of every scene on the page, the still part and the moving part. Runs inside test.html?blank=1
(async () => {
  const out = [];
  for (const key of Object.keys(SCENES)) {
    try {
      const t0 = performance.now(), K = makeKit(THREE, 11), d = SCENES[key].build(K, moreParts(K)), root = K.done(); let mt = 0; if (d.movers) d.movers.traverse(m => { if (m.isMesh) mt += m.geometry.attributes.position.count / 3 * (m.count || 1); });
      out.push(`${key}: ${root.tris} still, ${Math.round(mt)} moving, ${root.tris + Math.round(mt)} in all, ${root.children.length} meshes, ${d.labels.length} names, box ${d.box.join(' x ')}, ${Math.round(performance.now() - t0)} ms`);
      const drop = g => g && g.traverse(m => { if (m.isMesh) { m.geometry.dispose(); } }); drop(root); drop(d.movers);
    } catch (e) { out.push(key + ': ERROR ' + e.message); }
    await new Promise(r => setTimeout(r, 30));
  }
  return out.join('\n');
})()
