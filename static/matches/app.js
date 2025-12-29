(function () {
  const leagueSelect = document.getElementById("id_league");
  const teamSelect = document.getElementById("id_team");
  const oppSelect = document.getElementById("id_opponent_team");

  // 如果不在新增/編輯頁，就不做事
  if (!leagueSelect || !teamSelect) return;

  function fillSelect(selectEl, teams, keepValue) {
    const current = keepValue ? selectEl.value : "";
    selectEl.innerHTML = "";

    // 預設空白選項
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

    // 若要保留原本選項且 still exists
    if (keepValue && current) {
      selectEl.value = current;
      // 如果不在 options 裡，會回到空白
    }
  }

  async function loadTeams(leagueId) {
    if (!leagueId) {
      fillSelect(teamSelect, [], false);
      if (oppSelect) fillSelect(oppSelect, [], false);
      return;
    }

    try {
      const res = await fetch(`/api/teams/?league=${leagueId}`, {
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      if (!res.ok) throw new Error("HTTP " + res.status);
      const data = await res.json(); // { teams: [{id,name},...] }

      const teams = data.teams || [];
      fillSelect(teamSelect, teams, false);
      if (oppSelect) fillSelect(oppSelect, teams, false);
    } catch (err) {
      console.error("loadTeams failed:", err);
      // 失敗就清空，避免用到舊資料
      fillSelect(teamSelect, [], false);
      if (oppSelect) fillSelect(oppSelect, [], false);
    }
  }

  leagueSelect.addEventListener("change", function () {
    loadTeams(leagueSelect.value);
  });

  // 頁面載入時：如果 league 已經有值（例如回填、編輯），就先載入一次
  if (leagueSelect.value) {
    loadTeams(leagueSelect.value);
  }
})();
