/* Email sign-up box for the daily brief pages.
 *
 * Shared by every page in /briefs/, so the form lives in one place.
 * Sign-ups go to a Kit (kit.com) form. Kit sends its own confirmation email
 * (double opt-in) before anyone is added to the list.
 *
 * Until KIT_FORM_ID is filled in, this script shows nothing at all.
 */
(function () {
  var KIT_FORM_ID = ""; // Kit form ID, digits only, e.g. "1234567"

  if (!/^\d+$/.test(KIT_FORM_ID)) return;
  if (document.getElementById("brief-subscribe")) return;

  var css =
    "#brief-subscribe{padding:clamp(28px,4vw,48px) max(5vw,16px);border-top:1px solid var(--rule,#dcdad6);background:var(--panel,#f4f3f1)}" +
    "#brief-subscribe .sub-in{max-width:980px;margin:0 auto;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px 40px;align-items:center}" +
    "#brief-subscribe .sub-k{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--mag,#c3134f);font-weight:600;margin:0 0 6px}" +
    "#brief-subscribe h2{font-family:Newsreader,Georgia,serif;font-size:clamp(24px,2.6vw,32px);line-height:1.1;letter-spacing:-.02em;margin:0 0 8px;color:var(--ink,#141414)}" +
    "#brief-subscribe p{margin:0;color:var(--mute,#5b5b5b);font-size:15px;text-align:left}" +
    "#brief-subscribe form{display:flex;flex-wrap:wrap;gap:10px}" +
    "#brief-subscribe input{flex:1 1 220px;font:inherit;font-size:15px;padding:11px 14px;border:1px solid var(--rule,#dcdad6);border-radius:6px;background:var(--bg,#fff);color:var(--ink,#141414)}" +
    "#brief-subscribe input:focus-visible,#brief-subscribe button:focus-visible{outline:2px solid var(--cob,#1e44c8);outline-offset:2px}" +
    "#brief-subscribe button{font:inherit;font-size:15px;font-weight:600;padding:11px 20px;border:0;border-radius:6px;background:var(--mag,#c3134f);color:#fff;cursor:pointer}" +
    "#brief-subscribe button:hover{filter:brightness(1.08)}" +
    "#brief-subscribe .sub-note{flex-basis:100%;font-size:13px}" +
    "@media(max-width:700px){#brief-subscribe .sub-in{grid-template-columns:minmax(0,1fr)}}";

  var style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  var box = document.createElement("section");
  box.id = "brief-subscribe";
  box.setAttribute("aria-labelledby", "brief-subscribe-h");
  box.innerHTML =
    '<div class="sub-in">' +
    "<div>" +
    '<p class="sub-k">Free, once a day</p>' +
    '<h2 id="brief-subscribe-h">Get the daily AI &times; biology brief by email</h2>' +
    "<p>Five or six real developments in AI for biology, genetics and biotech, in plain words, with a source link for every item.</p>" +
    "</div>" +
    '<form method="post" target="_blank" action="https://app.kit.com/forms/' + KIT_FORM_ID + '/subscriptions">' +
    '<label for="brief-subscribe-email" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Email address</label>' +
    '<input id="brief-subscribe-email" type="email" name="email_address" placeholder="you@example.com" autocomplete="email" required>' +
    '<button type="submit">Subscribe</button>' +
    '<p class="sub-note">You will get one email to confirm. Unsubscribe any time from any email.</p>' +
    "</form>" +
    "</div>";

  function place() {
    var footer = document.querySelector("body > footer");
    if (footer) footer.parentNode.insertBefore(box, footer);
    else document.body.appendChild(box);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", place);
  else place();
})();
