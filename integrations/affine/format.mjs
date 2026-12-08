// Pure formatting helpers. No network, credentials, or document writes.
const progressLabel = /上[周週].*(?:進展|进展)|本[周週].*(?:重點|重点)|風險|风险|跨組|跨组/;
const emptyValue = value => !String(value ?? '').trim() || /^[-—_\s]+$/.test(String(value)) || /^(待填寫|待填写)$/.test(String(value).trim());

export function assertAccountPrivileges(features, allowAdmin = false) {
  if (!Array.isArray(features) || features.some(value => typeof value !== 'string')) {
    throw new Error('Account privileges could not be verified');
  }
  if (!allowAdmin && features.some(value => /^(admin|administrator)$/i.test(value))) {
    throw new Error('An administrator session is not permitted for meeting Q&A');
  }
}

export function decodeTable(data) {
  const ordered = (kind, marker) => Object.keys(data)
    .filter(key => key.startsWith(`prop:${kind}.`) && key.endsWith(`.${marker}`))
    .map(key => String(data[key]))
    .sort((a, b) => {
      const x = String(data[`prop:${kind}.${a}.order`] || '');
      const y = String(data[`prop:${kind}.${b}.order`] || '');
      return x < y ? -1 : x > y ? 1 : 0;
    });
  const rows = ordered('rows', 'rowId');
  const columns = ordered('columns', 'columnId');
  return rows.map(row => columns.map(column => String(data[`prop:cells.${row}:${column}.text`] ?? '')));
}

export function renderTable(rows) {
  return rows.map(row => row.map(cell => String(cell).replace(/\r?\n/g, ' / ')).join(' | ')).join('\n');
}

export function mergeTables(markdown, tables) {
  const visible = [];
  const content = markdown.replace(/<!-- unsupported: flavour=affine:table blockId=([^\s]+) -->/g, (placeholder, id) => {
    if (!tables.has(id)) throw new Error('A referenced table could not be read');
    const rows = tables.get(id);
    visible.push(rows);
    return renderTable(rows);
  });
  const progressRows = visible.flat().filter(row => row.length >= 2 && progressLabel.test(String(row[0])));
  return {
    markdown: content,
    hasUpdates: progressRows.length ? progressRows.some(row => row.slice(1).some(cell => !emptyValue(cell))) : null,
  };
}

export function meetingDate(title, markdown) {
  const explicit = markdown.match(/(?:会议日期|會議日期)\s*[：:]\s*(20\d{2})[.\-/年](\d{1,2})[.\-/月](\d{1,2})/);
  const fallback = String(title).trim().match(/^(20\d{2})(\d{2})(\d{2})$/);
  const match = explicit || fallback;
  if (!match) throw new Error('A meeting date is required');
  const [year, month, day] = match.slice(1).map(Number);
  const parsed = new Date(Date.UTC(year, month - 1, day));
  if (parsed.getUTCFullYear() !== year || parsed.getUTCMonth() !== month - 1 || parsed.getUTCDate() !== day) {
    throw new Error('Invalid meeting date');
  }
  return parsed.toISOString().slice(0, 10);
}
