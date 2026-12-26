// The models' colours come as light they give off. Make them the surface, so our light falls on it.
export function dress(model, surface) {
  model.traverse(({ material }) => {
    if (!material) return;
    if (material.emissiveMap) {
      Object.assign(material, { map: material.emissiveMap, emissiveMap: null });
      material.color.set(0xffffff);
      material.emissive.set(0x000000);
    }
    Object.assign(material, surface);
    material.needsUpdate = true;
  });
}
