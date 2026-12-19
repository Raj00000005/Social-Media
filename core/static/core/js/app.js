(() => {
  const csrf = document.querySelector('meta[name="csrf"]').content;

  const send = async (url) => {
    const res = await fetch(url, {
      method: "POST",
      headers: { "X-CSRFToken": csrf, "X-Requested-With": "XMLHttpRequest" },
    });
    if (!res.ok) throw new Error("Request failed");
    return res.json();
  };

  // Avatars: a colour and initial derived from the username.
  document.querySelectorAll(".avatar[data-name]").forEach((el) => {
    const name = el.dataset.name;
    let h = 0;
    for (const ch of name) h = (h * 31 + ch.charCodeAt(0)) % 360;
    el.style.setProperty("--hue", h);
    el.textContent = name.charAt(0).toUpperCase();
  });

  // Like / unlike without reloading.
  document.addEventListener("click", async (e) => {
    const like = e.target.closest("[data-like]");
    if (like) {
      like.disabled = true;
      try {
        const data = await send(like.dataset.like);
        like.classList.toggle("on", data.liked);
        like.setAttribute("aria-pressed", data.liked);
        like.querySelector(".label").textContent = data.liked ? "Liked" : "Like";
        like.querySelector(".n").textContent = data.count;
      } catch { alert("Couldn't update your like. Try again."); }
      like.disabled = false;
      return;
    }

    // Follow / unfollow without reloading.
    const follow = e.target.closest("[data-follow]");
    if (follow) {
      follow.disabled = true;
      try {
        const data = await send(follow.dataset.follow);
        follow.textContent = data.following ? "Following" : "Follow";
        follow.classList.toggle("ghost", data.following);
        follow.classList.toggle("on", data.following);
        follow.setAttribute("aria-pressed", data.following);
        const counter = document.querySelector("[data-followers-count]");
        if (counter) counter.textContent = data.followers;
      } catch { alert("Couldn't update follow. Try again."); }
      follow.disabled = false;
    }
  });

  // Confirm destructive actions.
  document.addEventListener("submit", (e) => {
    const msg = e.target.dataset.confirm;
    if (msg && !confirm(msg)) e.preventDefault();
  });

  // Live character counters.
  document.querySelectorAll("[data-counter]").forEach((input) => {
    const out = document.querySelector(`.count[data-for="${input.id}"]`);
    if (!out) return;
    const max = +input.dataset.counter;
    const update = () => {
      const left = max - input.value.length;
      out.textContent = left;
      out.classList.toggle("low", left < 20);
    };
    input.addEventListener("input", update);
    update();
  });
})();
