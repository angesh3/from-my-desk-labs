(function () {
  "use strict";

  var API = {
    presets: "/api/labs/009/presets",
    start: "/api/labs/009/start",
    step: "/api/labs/009/step"
  };

  var state = {
    presetId: null,
    elapsedSeconds: 0,
    milestonesReached: [],
    milestoneAtSeconds: {},
    actionsTaken: [],
    factsKnown: [],
    evidenceIds: [],
    checkpointReached: false
  };

  function $(id) {
    return document.getElementById(id);
  }

  function setText(id, value) {
    var el = $(id);
    if (el) el.textContent = value;
  }

  function show(el, on) {
    if (!el) return;
    el.hidden = !on;
  }

  function milestoneStatusLabel(reached) {
    return reached ? "Reached" : "Not yet";
  }

  function renderMilestones(milestones) {
    var root = $("lab009-milestones");
    if (!root) return;
    root.innerHTML = "";
    (milestones || []).forEach(function (m) {
      var li = document.createElement("li");
      li.className = "lab009-milestone" + (m.reached ? " is-reached" : "");
      li.setAttribute("data-status", m.reached ? "reached" : "pending");
      var title = document.createElement("strong");
      title.textContent = m.label;
      var status = document.createElement("span");
      status.className = "lab009-milestone-status";
      status.textContent = milestoneStatusLabel(m.reached);
      var time = document.createElement("span");
      time.className = "lab009-milestone-time";
      time.textContent = m.reached && m.at_clock ? ("at " + m.at_clock) : "—";
      li.appendChild(title);
      li.appendChild(document.createTextNode(" "));
      li.appendChild(status);
      li.appendChild(document.createTextNode(" "));
      li.appendChild(time);
      if (m.note) {
        var note = document.createElement("p");
        note.className = "hint";
        note.textContent = m.note;
        li.appendChild(note);
      }
      root.appendChild(li);
    });
  }

  function renderEvidence(items) {
    var root = $("lab009-evidence");
    if (!root) return;
    root.innerHTML = "";
    if (!items || !items.length) {
      var empty = document.createElement("li");
      empty.textContent = "No evidence recorded yet.";
      root.appendChild(empty);
      return;
    }
    items.forEach(function (item) {
      var li = document.createElement("li");
      var independence =
        item.independence === "independent"
          ? "Independent"
          : item.independence === "self_report"
            ? "Self-report / ticket (not proof)"
            : "Unspecified";
      li.innerHTML = "";
      var strong = document.createElement("strong");
      strong.textContent = item.at_clock + " · " + independence;
      li.appendChild(strong);
      var p = document.createElement("p");
      p.textContent = item.summary;
      li.appendChild(p);
      root.appendChild(li);
    });
  }

  function renderActions(actions) {
    var root = $("lab009-actions");
    if (!root) return;
    root.innerHTML = "";
    if (state.checkpointReached) {
      var done = document.createElement("p");
      done.className = "hint";
      done.textContent = "Checkpoint reached. Reset or choose another preset to run again.";
      root.appendChild(done);
      return;
    }
    if (!actions || !actions.length) {
      var none = document.createElement("p");
      none.className = "hint";
      none.textContent = "No actions available. Reset or choose another path.";
      root.appendChild(none);
      return;
    }
    actions.forEach(function (action) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "button lab009-action";
      btn.setAttribute("data-action-id", action.action_id);
      btn.setAttribute(
        "aria-label",
        action.label + ", advances clock by " + action.advances_seconds + " seconds"
      );
      var label = document.createElement("strong");
      label.textContent = action.label;
      var meta = document.createElement("span");
      meta.textContent = "+" + action.advances_seconds + "s on the simulated clock";
      var desc = document.createElement("span");
      desc.className = "hint";
      desc.textContent = action.description || "";
      btn.appendChild(label);
      btn.appendChild(document.createElement("br"));
      btn.appendChild(meta);
      if (action.description) {
        btn.appendChild(document.createElement("br"));
        btn.appendChild(desc);
      }
      btn.addEventListener("click", function () {
        takeStep(action.action_id);
      });
      root.appendChild(btn);
    });
  }

  function renderDebrief(debrief) {
    var panel = $("lab009-debrief");
    if (!panel) return;
    if (!debrief) {
      show(panel, false);
      return;
    }
    show(panel, true);
    setText("lab009-debrief-outcome", debrief.outcome_label || "");
    setText("lab009-debrief-tradeoff", debrief.availability_tradeoff || "");
    setText("lab009-debrief-residual", debrief.residual_exposure || "");
    setText("lab009-debrief-prep", debrief.preparation_record || "");
    setText("lab009-debrief-note", debrief.five_minutes_note || "");

    function fillList(id, items) {
      var root = $(id);
      if (!root) return;
      root.innerHTML = "";
      (items || []).forEach(function (text) {
        var li = document.createElement("li");
        li.textContent = text;
        root.appendChild(li);
      });
    }
    fillList("lab009-debrief-changed", debrief.what_changed);
    fillList("lab009-debrief-verified", debrief.independently_verified);
    fillList("lab009-debrief-unknown", debrief.still_unknown);
  }

  function applyResponse(data) {
    state.elapsedSeconds = data.elapsed_seconds || 0;
    state.checkpointReached = !!data.checkpoint_reached;
    state.milestonesReached = (data.milestones || [])
      .filter(function (m) { return m.reached; })
      .map(function (m) { return m.kind; });
    state.milestoneAtSeconds = {};
    (data.milestones || []).forEach(function (m) {
      if (m.reached && typeof m.at_seconds === "number") {
        state.milestoneAtSeconds[m.kind] = m.at_seconds;
      }
    });
    state.actionsTaken = (data.actions_taken || []).map(function (row) {
      return row.action_id;
    });
    state.factsKnown = data.facts_known || [];
    state.evidenceIds = (data.evidence_log || []).map(function (item) {
      return item.evidence_id;
    });

    setText("lab009-clock", data.clock_display || "00:00");
    var clock = $("lab009-clock");
    if (clock) {
      clock.setAttribute(
        "data-status",
        data.checkpoint_reached ? "checkpoint" : data.elapsed_seconds > 0 ? "running" : "ready"
      );
    }
    setText("lab009-summary", data.summary || "");
    setText("lab009-last-note", data.last_action_note || "");
    renderMilestones(data.milestones || []);
    renderEvidence(data.evidence_log || []);
    renderActions(data.available_actions || []);
    renderDebrief(data.debrief || null);

    var live = $("lab009-live");
    if (live) {
      live.textContent =
        "Simulated clock " +
        (data.clock_display || "00:00") +
        (data.checkpoint_reached ? ". Five-minute checkpoint reached." : ".");
    }
  }

  function postJson(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(body)
    }).then(function (resp) {
      return resp.json().then(function (data) {
        if (!resp.ok) {
          var detail = data && data.detail;
          var message =
            (detail && detail.reason) ||
            (typeof detail === "string" ? detail : null) ||
            "Request failed.";
          throw new Error(message);
        }
        return data;
      });
    });
  }

  function startPreset(presetId) {
    state.presetId = presetId;
    state.elapsedSeconds = 0;
    state.milestonesReached = [];
    state.milestoneAtSeconds = {};
    state.actionsTaken = [];
    state.factsKnown = [];
    state.evidenceIds = [];
    state.checkpointReached = false;
    setText("lab009-error", "");
    document.querySelectorAll(".preset-card").forEach(function (card) {
      var selected = card.getAttribute("data-preset") === presetId;
      card.setAttribute("aria-pressed", selected ? "true" : "false");
      var badge = card.querySelector(".preset-selected-label");
      if (badge) badge.hidden = !selected;
    });
    return postJson(API.start, { preset_id: presetId }).then(applyResponse);
  }

  function takeStep(actionId) {
    if (!state.presetId || state.checkpointReached) return;
    setText("lab009-error", "");
    postJson(API.step, {
      preset_id: state.presetId,
      action_id: actionId,
      elapsed_seconds: state.elapsedSeconds,
      milestones_reached: state.milestonesReached,
      milestone_at_seconds: state.milestoneAtSeconds,
      actions_taken: state.actionsTaken,
      facts_known: state.factsKnown,
      evidence_ids: state.evidenceIds
    })
      .then(applyResponse)
      .catch(function (err) {
        setText("lab009-error", err.message || "Step failed.");
      });
  }

  function resetRun() {
    if (!state.presetId) {
      setText("lab009-error", "Select a preset to begin.");
      return;
    }
    startPreset(state.presetId).catch(function (err) {
      setText("lab009-error", err.message || "Reset failed.");
    });
  }

  function bindPresets() {
    document.querySelectorAll(".preset-card[data-preset]").forEach(function (card) {
      card.addEventListener("click", function () {
        var id = card.getAttribute("data-preset");
        startPreset(id).catch(function (err) {
          setText("lab009-error", err.message || "Could not start preset.");
        });
      });
    });
  }

  function init() {
    bindPresets();
    var reset = $("lab009-reset");
    if (reset) reset.addEventListener("click", resetRun);
    setText("lab009-clock", "00:00");
    renderMilestones([
      { kind: "alert_acknowledged", label: "Alert acknowledged", reached: false },
      { kind: "containment_applied", label: "Containment applied", reached: false },
      { kind: "containment_verified", label: "Containment verified", reached: false }
    ]);
    renderEvidence([]);
    renderActions([]);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
