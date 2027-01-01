(function () {
  "use strict";
  var T = window.LLM4RAIL_I18N.t;
  var all = (window.LLM4RAIL_DATA && window.LLM4RAIL_DATA.instances) || [];
  var q = document.getElementById("q"), lib = document.getElementById("lib"), set = document.getElementById("set"), st = document.getElementById("status");
  var body = document.getElementById("rows"), count = document.getElementById("count");
  var libs = ["PESPlib", "TimPassLib", "DISPLIB", "MIPLIB 2017"];

  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function num(n, digits) {
    if (n == null || n === "") return "–";
    return Number.isInteger(n) ? n.toLocaleString("en-US") : n.toLocaleString("en-US", { maximumFractionDigits: digits == null ? 2 : digits });
  }
  function percent(gap, digits) {
    return gap == null ? "–" : gap === 0 ? "0%" : (gap * 100).toFixed(digits) + "%";
  }
  function experimentLine(value, label) {
    return "<span class='sub'>" + esc(label || T.experiment) + " · " + value + "</span>";
  }
  function comparison(published, solver, assisted, showLabels) {
    var labels = [T.published, T.solverOnly, T.assisted];
    return [published, solver, assisted].map(function (value, i) {
      var label = "<span class='" + (showLabels ? "method" : "sr-only") + "'>" + esc(labels[i]) + "</span>";
      return "<span class='comparison-line'>" + label + "<span>" + value + "</span></span>";
    }).join("");
  }
  function difference(value, reference) {
    if (value == null) return "–";
    var delta = value - reference;
    return (delta > 0 ? "+" : "") + num(delta);
  }
  function opt(value, label) { var o = document.createElement("option"); o.value = value; o.textContent = label; return o; }
  function recordLink(label, record, source, evidence) {
    var citation = esc(record).replace(/\d{4}-\d{2}-\d{2}/g, "<time>$&</time>");
    return esc(label) + " · <a href='" + esc(source) + "' title='" + esc(T.evidence[evidence]) + "'>" + citation + "</a>";
  }

  lib.appendChild(opt("", T.allLibs)); libs.forEach(function (l) { lib.appendChild(opt(l, l)); });
  st.appendChild(opt("", T.allStatus)); ["open", "optimal", "no_bound"].forEach(function (s) { st.appendChild(opt(s, T.status[s])); });
  function fillSets() {
    var keep = set.value; set.innerHTML = ""; set.appendChild(opt("", T.allSets));
    var seen = {};
    all.forEach(function (r) { if ((!lib.value || r.library === lib.value) && !seen[r.set]) { seen[r.set] = 1; set.appendChild(opt(r.set, T.set[r.set])); } });
    set.value = seen[keep] ? keep : "";
  }

  // read initial filters from the hash, e.g. #DISPLIB
  function fromHash() {
    var h = decodeURIComponent((location.hash || "").slice(1));
    lib.value = libs.indexOf(h) !== -1 ? h : "";
    fillSets();
  }
  fromHash();

  function render() {
    var term = q.value.trim().toLowerCase();
    var rows = all.filter(function (r) {
      if (lib.value && r.library !== lib.value) return false;
      if (set.value && r.set !== set.value) return false;
      if (st.value && r.status !== st.value) return false;
      if (term && [r.instance, r.library, T.set[r.set], r.record, r.bound_record, r.family].join(" ").toLowerCase().indexOf(term) === -1) return false;
      return true;
    });
    body.innerHTML = rows.map(function (r) {
      var u = r.size_kind ? T.size[r.size_kind] : null;
      var size = u ? "<span class='lib'>" + num(r.n1) + esc(u[0]) + "</span><span class='sub'>" + num(r.n2) + esc(u[1]) + "</span>" : "–";
      var isTimPassLib = r.library === "TimPassLib";
      var isPESPlib = r.library === "PESPlib";
      var hasAssistedPESP = isPESPlib && r.llm_verified_objective != null;
      var isMIPLIB = r.library === "MIPLIB 2017";
      var verified = r.llm4rail_primal;
      var verifiedLink = verified == null ? "" : "<a href='" + esc(r.evidence_url) + "' title='" +
        esc(T.tip.verifiedObjective) + "'>" + num(verified) + "</a>";
      var objective = num(r.best_known);
      var lowerBound = num(r.best_bound);
      var gap = percent(r.gap, r.gap < 0.1 ? 2 : 1);
      var result = esc(T.llm4rail[r.llm4rail]);
      var runBound = isTimPassLib ? r.gurobi_lower_bound : r.llm4rail_dual;
      var experimentGap = isTimPassLib ? r.verified_gap : null;
      if (!isTimPassLib && verified != null && runBound != null) {
        if (verified === runBound) experimentGap = 0;
        else if (verified !== 0) experimentGap = (verified - runBound) / Math.abs(verified);
      }
      if (isTimPassLib || hasAssistedPESP) {
        var assistedValue = num(r.llm_verified_objective);
        if (hasAssistedPESP) {
          assistedValue = "<a href='" + esc(r.evidence_url) + "/llm' title='" +
            esc(T.tip.verifiedObjective) + "'>" + assistedValue + "</a>";
        }
        objective = comparison(objective, verifiedLink || "–", assistedValue, true);
        lowerBound = comparison(lowerBound, num(runBound, isPESPlib ? 2 : 4), num(r.llm_global_bound, 4));
        gap = comparison(gap, percent(experimentGap, 4), percent(r.llm_verified_gap, 4));
        result = comparison(esc(T.vsPublished), difference(verified, r.best_known),
          difference(r.llm_verified_objective, r.best_known));
      } else if ((isMIPLIB || isPESPlib) && (verified != null || runBound != null)) {
        var label = isMIPLIB ? "Gurobi" : T.experiment;
        objective += experimentLine(verifiedLink || num(verified), label);
        lowerBound += experimentLine(num(runBound, 2), label);
        gap += experimentLine(percent(experimentGap, 4), label);
        var runs = window.LLM4RAIL_DATA.miplib_no_start;
        var run = isMIPLIB && runs && runs[r.instance];
        if (run) {
          var link = "<a href='" + esc(r.evidence_url) + "/llm'>" + num(run.primal) + "</a>";
          objective += experimentLine(link, "LLM+Gurobi");
          lowerBound += experimentLine(num(run.dual) + " (" + esc(run.dual_evidence) + ")", "LLM+Gurobi");
          gap += experimentLine(percent((run.primal - run.dual) / Math.abs(run.primal), 4), "LLM+Gurobi");
        }
      } else if (verifiedLink) {
        result += "<br>" + verifiedLink;
      }
      var sharedRecord = r.source === r.bound_source && r.record === r.bound_record && r.upper_evidence === r.bound_evidence;
      var records = recordLink(sharedRecord ? T.source.both : T.source.upper, r.record, r.source, r.upper_evidence);
      if (r.bound_source && !sharedRecord) {
        records += "<br>" + recordLink(T.source.lower, r.bound_record, r.bound_source, r.bound_evidence);
      }
      return "<tr>" +
        "<td class='mono'>" + esc(r.instance) + "</td>" +
        "<td><span class='lib'>" + esc(r.library) + "</span><span class='sub'>" + esc(T.set[r.set]) + "</span></td>" +
        "<td class='num'>" + size + "</td>" +
        "<td class='num'>" + objective + "</td>" +
        "<td class='num'>" + lowerBound + "</td>" +
        "<td class='num'>" + gap + "</td>" +
        "<td class='nw'><span class='status s-" + r.status + "'>" + esc(T.status[r.status]) + "</span></td>" +
        "<td class='rec'>" + records + "</td>" +
        "<td>" + result + "</td>" +
        "</tr>";
    }).join("") || "<tr><td colspan='9'>" + T.none + "</td></tr>";
    count.textContent = T.count(rows.length, all.length);
  }

  lib.addEventListener("input", function () {
    fillSets(); render();
    history.replaceState(null, "", lib.value ? "#" + encodeURIComponent(lib.value) : location.pathname + location.search);
  });
  window.addEventListener("hashchange", function () { fromHash(); render(); });
  [q, set, st].forEach(function (e) { e.addEventListener("input", render); });
  render();
})();
