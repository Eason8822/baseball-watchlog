(function () {
  const leagueSelect = document.getElementById("id_league");
  const teamSelect = document.getElementById("id_team");
  const oppSelect = document.getElementById("id_opponent_team");

  if (!leagueSelect || !teamSelect) return;

  function fillSelect(selectEl, teams) {
    selectEl.innerHTML = "";

    const blank = document.createElement("option");
    blank.value = "";
    blank.textContent = "---------";
    selectEl.appendChild(blank);

    teams.forEach((t) => {
      const opt = document.createElement("option");
      opt.value = String(t.id);
      opt.textContent = t.name;
      selectEl.appendChild(opt);
    });
  }

  async function loadTeams(leagueId) {
    if (!leagueId) {
      fillSelect(teamSelect, []);
      if (oppSelect) fillSelect(oppSelect, []);
      return;
    }

    try {
      const res = await fetch(`/api/teams/?league=${leagueId}`, {
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      if (!res.ok) throw new Error("HTTP " + res.status);

      const data = await res.json(); // 期待 { teams: [{id,name},...] }
      const teams = data.teams || [];

      fillSelect(teamSelect, teams);
      if (oppSelect) fillSelect(oppSelect, teams);
    } catch (err) {
      console.error("loadTeams failed:", err);
      fillSelect(teamSelect, []);
      if (oppSelect) fillSelect(oppSelect, []);
    }
  }

  leagueSelect.addEventListener("change", () => {
    loadTeams(leagueSelect.value);
  });

  if (leagueSelect.value) {
    loadTeams(leagueSelect.value);
  }
})();
