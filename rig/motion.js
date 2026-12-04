// DragonBones matrix composition for hierarchical hip/knee and neck motions.
// The Pixi adapter is unused; a placeholder lets the package load its core.
global.PIXI = {Sprite: function () {}};
const db = require("dragonbones.js");
const deg = Math.PI / 180;
function joint(x, y, angle, parent) {
    const transform = new db.Transform(x, y, 0, angle * deg, 1, 1);
    const matrix = new db.Matrix();
    transform.toMatrix(matrix);
    if (parent) matrix.concat(parent);
    return matrix;
}
const frames=[];
for (let f=0; f<=48; ++f) {
    const phase = f / 24 * Math.PI * 2;
    const root=joint(0, Math.sin(phase*2)*1.8, 0);
    const l=joint(0,0,Math.sin(phase)*12,root);
    const r=joint(0,0,-Math.sin(phase)*12,root);
    const kneeL=joint(0,0,Math.max(0,-Math.sin(phase))*17,l);
    const kneeR=joint(0,0,Math.max(0,Math.sin(phase))*17,r);
    const angle=m=>Math.atan2(m.b,m.a)/deg;
    frames.push({f, bob:root.ty, l:angle(l),r:angle(r),kl:angle(kneeL)-angle(l),kr:angle(kneeR)-angle(r),head:Math.sin(phase)*2});
}
console.log(JSON.stringify(frames));
