// BE Playground in the browser - no server needed.
//
// The playground page (the same page as BE Studio) talks to /api/... addresses.
// On a server those are answered by `be playground`. Here this file answers
// them inside the browser instead:
//   /api/words, /api/examples  -> from be-data.json (made by tools/build_playground.py)
//   /api/check, /api/run       -> the real BE engine, running in be-worker.js
//
// So the playground is just files on a static host: always online, nothing to wake up.

(function () {
  "use strict";

  const CFG = window.BE || {};
  const RUN_SECONDS = 5;        // the same limit as the server playground
  const HARD_STOP_MS = 9000;    // if Python itself gets stuck, stop the worker

  let worker = null;
  let ready = false;
  let startError = null;
  let nextId = 1;
  const queue = [];             // jobs waiting for BE to finish loading
  const running = new Map();    // id -> job

  const data = fetch(CFG.data || "be-data.json").then((res) => res.json());

  function setStatus(text, cls) {
    const el = document.getElementById("status");
    if (el) { el.textContent = text; el.className = cls || ""; }
  }

  function errorAnswer(kind, message) {
    return { kind, message, line: null, text: kind + ": " + message };
  }

  const ranTooLong = {
    kind: "Runtime error", code: "E26", line: null,
    message: "The program ran too long, so it was stopped. Does a loop never end?",
    text: "Runtime error: The program ran too long, so it was stopped. " +
          "Does a loop never end?\n  More help: be explain E26",
  };

  // A job that can't get a real answer still gets a sensible one.
  function giveUp(job, error) {
    clearTimeout(job.timer);
    job.resolve(job.kind === "run" ? { output: "", error } : { error: null });
  }

  function send(job) {
    running.set(job.id, job);
    if (job.kind === "run") {
      job.timer = setTimeout(() => {
        running.delete(job.id);
        giveUp(job, ranTooLong);
        restart();
      }, HARD_STOP_MS);
    }
    worker.postMessage({ id: job.id, kind: job.kind, payload: job.payload });
  }

  function start() {
    ready = false;
    startError = null;
    worker = new Worker(CFG.worker || "be-worker.js");
    worker.onmessage = (event) => {
      const msg = event.data;
      if (msg.type === "ready") {
        ready = true;
        queue.splice(0).forEach(send);
        return;
      }
      if (msg.type === "failed") {
        startError = "BE could not start in this browser (" + msg.message + "). " +
                     "Check the internet connection and reload the page.";
        queue.splice(0).forEach((job) => giveUp(job, errorAnswer("Error", startError)));
        setStatus("BE could not start - reload the page", "bad");
        return;
      }
      const job = running.get(msg.id);
      if (!job) return;
      running.delete(msg.id);
      clearTimeout(job.timer);
      if (msg.ok) {
        job.resolve(msg.data);
      } else {
        giveUp(job, errorAnswer("Error", msg.message));
        if (msg.fatal) restart();
      }
    };
    worker.onerror = (event) => {
      event.preventDefault();
      startError = "BE could not start in this browser. Reload the page to try again.";
      queue.splice(0).forEach((job) => giveUp(job, errorAnswer("Error", startError)));
      running.forEach((job) => giveUp(job, errorAnswer("Error", startError)));
      running.clear();
    };
  }

  function restart() {
    if (worker) worker.terminate();
    running.forEach((job) => giveUp(job, ranTooLong));
    running.clear();
    start();
  }

  function ask(kind, payload) {
    return new Promise((resolve) => {
      const job = { id: nextId++, kind, payload, resolve, timer: null };
      if (startError) giveUp(job, errorAnswer("Error", startError));
      else if (ready) send(job);
      else {
        if (kind === "run") setStatus("Starting BE in your browser (only the first time)...");
        queue.push(job);
      }
    });
  }

  function reply(body, status) {
    return new Response(JSON.stringify(body), {
      status: status || 200,
      headers: { "Content-Type": "application/json; charset=utf-8" },
    });
  }

  async function answer(path, opts) {
    const body = opts && opts.body ? JSON.parse(opts.body) : {};
    if (path === "/api/words") {
      return reply((await data).words);
    }
    if (path === "/api/examples") {
      return reply({ examples: (await data).examples });
    }
    if (path === "/api/check") {
      return reply(await ask("check", { code: body.code || "" }));
    }
    if (path === "/api/run") {
      return reply(await ask("run", {
        code: body.code || "", input: body.input || "", step: !!body.step, time_limit: RUN_SECONDS,
      }));
    }
    return reply({ error: "Not available in the playground." }, 404);
  }

  const realFetch = window.fetch.bind(window);
  window.fetch = function (input, opts) {
    if (typeof input === "string" && input.startsWith("/api/")) {
      return answer(input.split("?")[0], opts);
    }
    return realFetch(input, opts);
  };

  start();
})();
