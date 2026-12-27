import { state, colors, mapZoom, mapPan } from '../state.js';
import { els, data, three, isSpcPrepCandidate, selectedMapFocus } from '../dataLoader.js';
import { filteredMapCandidates } from './candidateList.js';
import { mapRadius, stellarPosition } from '../logic/starCoordinates.js';
import { renderDistanceScale } from './starMapScale.js';
import { formatNumber } from '../i18n.js';
import { candidateHzColor, isConfirmedPlanet } from '../logic/colorFor.js';
import { liveSector, isObservedNow, LIVE_SECTOR_COLOR } from '../logic/liveSector.js';
import { updateLiveSectorLegend } from './liveSectorLegend.js';

const MAP_GROUPS = ["confirmed", "darkgreen", "green", "spc-prep", "yellow", "red", "violet", "gray"];

export function mapGroupOf(candidate) {
  if (isConfirmedPlanet(candidate)) return "confirmed";
  if (isSpcPrepCandidate(candidate)) return "spc-prep";
  return candidate.color;
}

const MAP_SCALE = 1.85;
const HALF_VIEW = 2.5;

export function map3dPosition(candidate, unitsPerLy = MAP_SCALE / mapRadius(data.candidates)) {
  const position = stellarPosition(candidate);
  if (!position) return null;
  // Convert equatorial coordinates to Three.js' Y-up frame.
  return { x: position.x * unitsPerLy, y: position.z * unitsPerLy, z: -position.y * unitsPerLy };
}

export function update3dCameraZoom() {
  if (!state.sceneReady || !three.camera) return;
  const focus = selectedMapFocus();
  const zoomFocus = Math.max(0, Math.min(1, (mapZoom - 1) / 4));
  const target = new THREE.Vector3(0, 0, 0);
  if (focus && three.selectedMesh?.visible) {
    three.scene.updateMatrixWorld();
    three.selectedMesh.getWorldPosition(target);
    target.multiplyScalar(zoomFocus);
  }
  target.x += mapPan.x3d;
  target.y += mapPan.y3d;
  three.camera.position.x = target.x;
  three.camera.position.y = target.y;
  three.camera.position.z = 8;
  three.camera.lookAt(target);
}

// The orthographic camera uses the same scene units per pixel at every depth.
export function map3dUnitsPerPixel() {
  if (!state.sceneReady || !three.camera) return 0;
  const height = Math.max(1, els.map3d.getBoundingClientRect().height);
  return (three.camera.top - three.camera.bottom) / (height * three.camera.zoom);
}

export function update3dData() {
  if (!state.sceneReady) return;
  const candidates = filteredMapCandidates().filter((candidate) => candidate.color !== "gray" && stellarPosition(candidate));
  const unitsPerLy = MAP_SCALE / mapRadius(data.candidates);
  if (state.mapMode === "3d") document.getElementById("visibleCount").textContent = formatNumber(candidates.length);
  const temp = new THREE.Object3D();
  MAP_GROUPS.forEach((key) => {
    const subset = candidates.filter((candidate) => mapGroupOf(candidate) === key);
    subset.forEach((candidate, index) => {
      const position = map3dPosition(candidate, unitsPerLy);
      const scale = Math.max(0.9, Math.min(1.25, 0.9 + Math.sqrt(Number(candidate.snr || 0)) / 40));
      temp.position.set(position.x, position.y, position.z);
      temp.scale.setScalar(scale);
      temp.updateMatrix();
      three.groups[key].mesh.setMatrixAt(index, temp.matrix);
    });
    three.groups[key].mesh.count = subset.length;
    three.groups[key].mesh.instanceMatrix.needsUpdate = true;
    three.groups[key].mesh.computeBoundingSphere();
  });
  setRingMarkers(three.hzMarkers, candidates.filter((candidate) => candidateHzColor(candidate)), unitsPerLy);
  setRingMarkers(three.confirmedMarkers, candidates.filter((candidate) => isConfirmedPlanet(candidate)), unitsPerLy);
  const live = liveSector();
  const observedNow = candidates.filter((candidate) => isObservedNow(candidate, live));
  setRingMarkers(three.liveMarkers, observedNow, unitsPerLy);
  updateLiveSectorLegend(live, observedNow.length);
  update3dSelection();
}

function setRingMarkers(markers, subset, unitsPerLy) {
  const positions = new Float32Array(subset.length * 3);
  subset.forEach((candidate, index) => {
    const p = map3dPosition(candidate, unitsPerLy);
    positions.set([p.x, p.y, p.z], index * 3);
  });
  markers.geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  markers.visible = subset.length > 0;
  if (subset.length) markers.geometry.computeBoundingSphere();
}

// Transparent point sprites remain circular as the 3D scene rotates.
// small dot at the upper right of the star (drawn off-centre in the sprite texture, so the star stays visible)
function cornerDotMarkers(color, size) {
  const tex = document.createElement('canvas');
  tex.width = tex.height = 64;
  const c = tex.getContext('2d');
  c.fillStyle = color;
  c.beginPath();
  c.arc(52, 12, 5, 0, Math.PI * 2);
  c.fill();
  return new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({
    map: new THREE.CanvasTexture(tex), size, sizeAttenuation: false,
    transparent: true, depthWrite: false, alphaTest: 0.01
  }));
}

function ringMarkers(color, size) {
  const ring = document.createElement('canvas');
  ring.width = ring.height = 64;
  const ringContext = ring.getContext('2d');
  ringContext.strokeStyle = color;
  ringContext.lineWidth = 3;
  ringContext.beginPath();
  ringContext.arc(32, 32, 25, 0, Math.PI * 2);
  ringContext.stroke();
  return new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({
    map: new THREE.CanvasTexture(ring), size, sizeAttenuation: false,
    transparent: true, depthWrite: false, alphaTest: 0.01
  }));
}

export function update3dSelection() {
  if (!state.sceneReady) return;
  const focus = selectedMapFocus();
  const position = focus && map3dPosition(focus);
  three.selectedMesh.visible = Boolean(position);
  if (position) three.selectedMesh.position.set(position.x, position.y, position.z);
  update3dCameraZoom();
}

export function resize3d() {
  if (!state.sceneReady || state.mapMode !== "3d") return;
  const { width, height } = els.map3d.getBoundingClientRect();
  if (width <= 0 || height <= 0) return;
  three.renderer.setSize(width, height, false);
  const halfUnit = HALF_VIEW / Math.min(width, height);
  Object.assign(three.camera, {
    left: -width * halfUnit,
    right: width * halfUnit,
    top: height * halfUnit,
    bottom: -height * halfUnit,
    zoom: Math.sqrt(mapZoom)
  });
  three.camera.updateProjectionMatrix();
  renderDistanceScale(MAP_SCALE / mapRadius(data.candidates) / map3dUnitsPerPixel(), width, "3d");
}

export function animate3d() {
  if (!state.sceneReady) return;
  three.rotation += 0.003;
  three.scene.rotation.y = three.rotation;
  three.scene.rotation.x = -0.18;
  update3dCameraZoom();
  three.renderer.render(three.scene, three.camera);
  requestAnimationFrame(animate3d);
}

export function init3dMap() {
  if (!window.THREE || state.sceneReady) return;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(window.devicePixelRatio || 1);
  els.map3d.innerHTML = "";
  els.map3d.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-HALF_VIEW, HALF_VIEW, HALF_VIEW, -HALF_VIEW, 0.1, 100);
  camera.position.set(0, 0, 8);
  scene.add(new THREE.AmbientLight(0xffffff, 0.9));

  const referenceGroup = new THREE.Group();
  const sunMesh = new THREE.Mesh(
    new THREE.SphereGeometry(0.07, 18, 18),
    new THREE.MeshBasicMaterial({ color: 0xf4c96d })
  );
  const sunHalo = new THREE.Mesh(
    new THREE.SphereGeometry(0.12, 16, 16),
    new THREE.MeshBasicMaterial({ color: 0xf4c96d, transparent: true, opacity: 0.2 })
  );
  referenceGroup.add(sunHalo);
  referenceGroup.add(sunMesh);
  scene.add(referenceGroup);

  const northSouthAxis = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(0, -1.8, 0),   // celestial south pole direction
    new THREE.Vector3(0, 1.8, 0)     // celestial north pole direction
  ]);
  const northSouthLine = new THREE.Line(
    northSouthAxis,
    new THREE.LineDashedMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.26,
      dashSize: 0.08,
      gapSize: 0.08
    })
  );
  northSouthLine.computeLineDistances();
  scene.add(northSouthLine);

  const groups = {};
  const maxInstances = Math.max(1, (data.candidates || []).length);
  MAP_GROUPS.forEach((key) => {
    const geometry = new THREE.SphereGeometry(key === "confirmed" ? 0.016 : 0.0065, 12, 10);
    const material = new THREE.MeshBasicMaterial({
      color: key === "spc-prep" ? colors.spcPrep : colors[key],
      transparent: true,
      opacity: key === "confirmed" ? 1 : 0.9
    });
    const mesh = new THREE.InstancedMesh(geometry, material, maxInstances);
    mesh.count = 0;
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    groups[key] = { mesh };
    scene.add(mesh);
  });

  const selectedGeometry = new THREE.SphereGeometry(0.028, 16, 12);
  const selectedMaterial = new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: true });
  const selectedMesh = new THREE.Mesh(selectedGeometry, selectedMaterial);
  scene.add(selectedMesh);

  const hzMarkers = ringMarkers(colors.hz, 7);
  const confirmedMarkers = ringMarkers(colors.confirmed, 16);
  scene.add(hzMarkers);
  scene.add(confirmedMarkers);
  const liveMarkers = cornerDotMarkers(LIVE_SECTOR_COLOR, 11);
  scene.add(liveMarkers);

  Object.assign(three, { renderer, scene, camera, groups, selectedMesh, hzMarkers, confirmedMarkers, liveMarkers, rotation: 0 });
  state.sceneReady = true;
  update3dCameraZoom();
  update3dData();
  resize3d();
  animate3d();
}

