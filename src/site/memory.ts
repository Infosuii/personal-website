/** Small things the browser remembers. Some people block storage, and the site has to open for them too. */
const keep = (store: () => Storage) => ({
  get(key: string) { try { return store().getItem(key); } catch { return null; } },
  set(key: string, value: string) { try { store().setItem(key, value); return true; } catch { return false; } },
});
export const memory = keep(() => localStorage);
export const visit = keep(() => sessionStorage);
