import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

let active = null;

function centerOnGround(object) {
  const bounds = new THREE.Box3().setFromObject(object);
  const center = bounds.getCenter(new THREE.Vector3());
  object.position.x -= center.x;
  object.position.z -= center.z;
  object.position.y -= bounds.min.y;
}

function showError(host, error) {
  const message = error instanceof Error ? error.message : String(error || 'Unknown rendering error');
  host.dataset.state = 'error';
  host.dataset.error = message;
  let panel = host.querySelector('.model-error-panel');
  if (!panel) {
    panel = document.createElement('div');
    panel.className = 'model-error-panel';
    panel.setAttribute('role', 'status');
    host.append(panel);
  }
  panel.replaceChildren();
  const title = document.createElement('strong');
  title.textContent = '3D scene could not render';
  const description = document.createElement('span');
  description.textContent = 'Check WebGL support and the local model decoder endpoints.';
  const detail = document.createElement('code');
  detail.textContent = message;
  panel.append(title, description, detail);
  const status = host.parentElement?.querySelector('#modelStateText');
  if (status) status.textContent = '3D scene unavailable · see details';
}

function fitCamera(camera, controls, object, aspect) {
  const bounds = new THREE.Box3().setFromObject(object);
  const size = bounds.getSize(new THREE.Vector3());
  const center = bounds.getCenter(new THREE.Vector3());
  const verticalFov = THREE.MathUtils.degToRad(camera.fov);
  const horizontalFov = 2 * Math.atan(Math.tan(verticalFov / 2) * Math.max(aspect, 0.55));
  const distance = Math.max(
    size.x / (2 * Math.tan(horizontalFov / 2)),
    size.y / (2 * Math.tan(verticalFov / 2)),
    size.z / (2 * Math.tan(verticalFov / 2))
  ) * 1.22;
  const direction = new THREE.Vector3(0.55, 0.48, 0.8).normalize();
  camera.position.copy(center).addScaledVector(direction, distance);
  camera.lookAt(center);
  controls.target.copy(center);
  controls.minDistance = Math.max(3, distance * 0.5);
  controls.maxDistance = distance * 2.8;
  controls.update();
}

async function mount(host) {
  if (!host || active?.host === host) return;
  dispose();

  const scene = new THREE.Scene();
  scene.background = null;

  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 120);
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  } catch (error) {
    showError(host, error);
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.setClearColor(0x000000, 0);
  renderer.domElement.setAttribute('aria-label', 'Interactive 3D reference view of four production workstations');
  host.replaceChildren(renderer.domElement);

  const roomEnvironment = new RoomEnvironment();
  const environmentGenerator = new THREE.PMREMGenerator(renderer);
  const environmentTexture = environmentGenerator.fromScene(roomEnvironment).texture;
  scene.environment = environmentTexture;
  scene.environmentIntensity = 0.82;
  environmentGenerator.dispose();
  roomEnvironment.dispose();

  scene.add(new THREE.HemisphereLight('#ffffff', '#a7a0ad', 2.1));
  const key = new THREE.DirectionalLight('#ffffff', 3.0);
  key.position.set(-4, 8, 5);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.left = -9;
  key.shadow.camera.right = 9;
  key.shadow.camera.top = 8;
  key.shadow.camera.bottom = -8;
  key.shadow.bias = -0.00015;
  scene.add(key);

  const fill = new THREE.DirectionalLight('#80276c', 0.52);
  fill.position.set(7, 4, -5);
  scene.add(fill);

  const rim = new THREE.DirectionalLight('#f6a117', 0.3);
  rim.position.set(-7, 3, -4);
  scene.add(rim);

  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(15, 7),
    new THREE.MeshStandardMaterial({ color: '#c4c6cb', roughness: 0.92, metalness: 0.02 })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.025;
  floor.receiveShadow = true;
  scene.add(floor);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 0.42, 0);
  controls.enableDamping = true;
  controls.dampingFactor = 0.075;
  controls.minDistance = 5;
  controls.maxDistance = 35;
  controls.minPolarAngle = 0.2;
  controls.maxPolarAngle = Math.PI * 0.48;
  controls.enablePan = false;
  controls.update();

  active = { host, scene, camera, renderer, controls, environmentTexture, resizeObserver: null };
  const resize = () => {
    const width = Math.max(1, host.clientWidth);
    const height = Math.max(1, host.clientHeight);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
  };
  active.resizeObserver = new ResizeObserver(resize);
  active.resizeObserver.observe(host);
  resize();

  renderer.domElement.addEventListener('webglcontextlost', (event) => {
    event.preventDefault();
    showError(host, new Error('The browser lost its WebGL context. Reload the page to restore the 3D view.'));
  });

  host.dataset.state = 'loading';
  const loader = new GLTFLoader();
  const textureLoader = new KTX2Loader();
  textureLoader.setTranscoderPath('/assets/basis/');
  textureLoader.detectSupport(renderer);
  loader.setKTX2Loader(textureLoader);
  loader.setMeshoptDecoder(MeshoptDecoder);
  try {
    const [longAsset, shortAsset] = await Promise.all([
      loader.loadAsync('/assets/models/prep-table-long.glb'),
      loader.loadAsync('/assets/models/prep-table-short.glb')
    ]);
    if (active?.host !== host) return;

    const stations = new THREE.Group();
    const positions = [-3.6, -1.2, 1.2, 3.6];
    positions.forEach((x) => {
      const table = longAsset.scene.clone(true);
      centerOnGround(table);
      table.position.set(x, 0, 0.15);
      table.traverse((part) => {
        if (part.isMesh) {
          part.castShadow = true;
          part.receiveShadow = true;
        }
      });
      stations.add(table);
    });

    [-5.25, 5.25].forEach((x) => {
      const feeder = shortAsset.scene.clone(true);
      centerOnGround(feeder);
      feeder.position.set(x, 0, -0.48);
      feeder.traverse((part) => {
        if (part.isMesh) {
          part.castShadow = true;
          part.receiveShadow = true;
        }
      });
      stations.add(feeder);
    });

    scene.add(stations);
    fitCamera(camera, controls, stations, Math.max(1, host.clientWidth) / Math.max(1, host.clientHeight));
    host.dataset.state = 'ready';
  } catch (error) {
    showError(host, error);
  } finally {
    textureLoader.dispose();
  }

  renderer.setAnimationLoop(() => {
    controls.update();
    renderer.render(scene, camera);
  });
}

function dispose() {
  if (!active) return;
  active.resizeObserver?.disconnect();
  active.renderer.setAnimationLoop(null);
  active.controls.dispose();
  active.environmentTexture?.dispose();
  active.scene.traverse((object) => {
    if (!object.isMesh) return;
    object.geometry.dispose();
    const materials = Array.isArray(object.material) ? object.material : [object.material];
    materials.forEach((material) => material.dispose());
  });
  active.renderer.dispose();
  active = null;
}

window.DyneoScene = { mount, dispose };
