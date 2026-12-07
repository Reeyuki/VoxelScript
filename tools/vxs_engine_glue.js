// VXS scene detection: first real line starts with a top-level key (same list as KNOWN in norm(), plus def/prefab)
const VXS_TOP=new Set(['size','look','mix','time','autofix','weather','palette','prefabs','ops','camera','light','var','vars','style','template','defaults','steps','seed','meta','harbor','graveyard','def','prefab']);
function vxsScene(t){const s=t.trim();if(!s||/^[{[`]/.test(s))return false;const l=s.split('\n').find(x=>x.trim()&&!x.trim().startsWith('//'));const m=l&&/^\s*("(?:[^"\\]|\\.)*"|[A-Za-z_]\w*)/.exec(l);if(!m)return false;return VXS_TOP.has(m[1][0]==='"'?JSON.parse(m[1]):m[1])}
function vxsParse(t){try{return vxsLoads(t)}catch(e){warn('VXS error: '+e.message,'VXS_ERROR','Fix the VXS syntax (see docs/VXS.md)');return null}}
