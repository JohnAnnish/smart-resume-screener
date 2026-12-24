// Run with node --test frontend/app.test.cjs from the repository root.
const test = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");

test("older match responses cannot overwrite the current job", async () => {
    const elements = new Map();
    const requests = [];
    const context = vm.createContext({
        console: { error() {} },
        alert() {},
        document: {
            getElementById(id) {
                if (!elements.has(id)) {
                    elements.set(id, {
                        value: "", textContent: "", innerHTML: "",
                        addEventListener() {}, appendChild() {}
                    });
                }
                return elements.get(id);
            }
        },
        fetch(url) {
            if (url.endsWith("/jobs/")) {
                return Promise.resolve({ ok: true, json: async () => [] });
            }
            return new Promise(resolve => requests.push(resolve));
        }
    });
    vm.runInContext(fs.readFileSync(path.join(__dirname, "app.js"), "utf8"), context);
    // Let the initial job-list request finish before changing the selection.
    await new Promise(resolve => setImmediate(resolve));
    elements.get("jobSelect").value = "1";
    const first = vm.runInContext('loadMatches("1")', context);
    elements.get("jobSelect").value = "2";
    const second = vm.runInContext('loadMatches("2")', context);
    requests[1]({ ok: false });
    await second;
    const result = elements.get("resultsArea");
    assert.match(result.textContent, /Could not load matches/);
    requests[0]({ ok: true, json: async () => [] });
    await first;
    assert.match(result.textContent, /Could not load matches/);
    assert.equal(result.innerHTML, "");
});

test("upload preflight rejects empty and oversized files", async () => {
    const context = vm.createContext({
        console: { error() {} }, alert() {},
        document: { getElementById: () => ({
            value: "", textContent: "", innerHTML: "", addEventListener() {}, appendChild() {}
        }) },
        fetch: async () => ({ ok: true, json: async () => [] })
    });
    vm.runInContext(fs.readFileSync(path.join(__dirname, "app.js"), "utf8"), context);
    assert.match(vm.runInContext("resumeFileError({size: 0})", context), /nonempty/);
    assert.match(vm.runInContext("resumeFileError({size: 10485761})", context), /10 MB/);
    assert.equal(vm.runInContext("resumeFileError({size: 10485760})", context), null);
});
