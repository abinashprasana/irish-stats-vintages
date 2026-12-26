// The archive as files published with the site, so nothing here waits for the API to wake.
const BASE = `${import.meta.env.BASE_URL}data/`;
const asked = new Map();

export function read(name) {
  if (!asked.has(name)) {
    const answer = fetch(`${BASE}${name}.json`).then((response) => {
      if (!response.ok) throw new Error(`${name}: ${response.status}`);
      return response.json();
    });
    // A failure is not kept, so that trying again really does.
    answer.catch(() => asked.delete(name));
    asked.set(name, answer);
  }
  return asked.get(name);
}
