// Read one explicitly approved document through a separately provisioned bridge.
// No private gcc-skills source or credentials are vendored in this public repo.
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { assertAccountPrivileges, decodeTable, meetingDate, mergeTables } from './format.mjs';
let stage = 'configuration';

async function main() {
  const docId = process.argv[2];
  const allowed = (process.env.AFFINE_MEETING_DOC_IDS || '').split(',').map(value => value.trim()).filter(Boolean);
  if (!docId || !allowed.includes(docId) || !/^[A-Za-z0-9_-]{1,128}$/.test(docId)) throw new Error('Unapproved document');
  const bridge = process.env.AFFINE_BRIDGE_DIR;
  const workspaceId = process.env.AFFINE_WORKSPACE_ID;
  if (!bridge || !workspaceId) throw new Error('Missing bridge configuration');
  // Override bridge .env values; this adapter never logs in or writes documents.
  process.env.AFFINE_ENDPOINT = 'https://docs.gccofficial.org';
  process.env.AFFINE_DISABLE_WRITE = '1';
  process.env.AFFINE_EMAIL = '';
  process.env.AFFINE_PASSWORD = '';
  const moduleAt = relative => import(pathToFileURL(resolve(bridge, relative)).href);
  stage = 'bridge-import';
  const [Y, config, websocket, crdt, markdown, graphql] = await Promise.all([
    moduleAt('node_modules/yjs/dist/yjs.mjs'), moduleAt('src/config.ts'),
    moduleAt('src/ws.ts'), moduleAt('src/yjs.ts'), moduleAt('src/markdown.ts'), moduleAt('src/graphql.ts'),
  ]);
  const cfg = config.loadConfig();
  stage = 'authentication';
  const cookie = await config.resolveAuthCookie(cfg);
  stage = 'account-privileges';
  const client = graphql.createGraphQLClient(cfg.graphqlUrl, cookie);
  const identity = await client.request('query { currentUser { features } }');
  assertAccountPrivileges(identity.currentUser?.features, process.env.AFFINE_ALLOW_ADMIN_SESSION === '1');
  stage = 'connection';
  const socket = await websocket.connectWorkspaceSocket(websocket.wsUrlFromEndpoint(cfg.endpoint), cookie);
  const doc = new Y.Doc();
  try {
    stage = 'workspace';
    await websocket.joinWorkspace(socket, workspaceId);
    stage = 'snapshot';
    const snapshot = await websocket.loadDoc(socket, workspaceId, docId);
    if (!snapshot.missing) throw new Error('Unreadable document');
    Y.applyUpdate(doc, Buffer.from(snapshot.missing, 'base64'));
    stage = 'structure';
    if (crdt.inspectDoc(doc).noteCount !== 1) throw new Error('Only single-note meeting records are supported');
    const collected = crdt.collectDoc(doc, { firstNoteOnly: true });
    stage = 'markdown';
    const body = markdown.blocksToMarkdown(collected);
    const tables = new Map();
    for (const [id, block] of doc.getMap('blocks')) {
      if (block instanceof Y.Map && block.get('sys:flavour') === 'affine:table') {
        tables.set(id, decodeTable(block.toJSON()));
      }
    }
    const result = mergeTables(body, tables);
    stage = 'meeting-date';
    process.stdout.write(JSON.stringify({
      docId, title: collected.title, meetingDate: meetingDate(collected.title, body),
      markdown: result.markdown, hasUpdates: result.hasUpdates,
    }) + '\n');
  } finally { socket.disconnect(); doc.destroy(); }
}

main().catch(() => {
  // Never print an upstream error body, cookie, credential file or source text.
  process.stderr.write(`AFFiNE meeting read failed (${stage})\n`);
  process.exitCode = 1;
});
