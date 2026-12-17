# Small screens: responsive by stylesheet

[u5CMS NG](../ng.md) · [Update an installation](upgrade.md) · [The new backend](backend.md) · [Compatibility](compatibility.md) · [Architecture and tests](architecture.md)

## Summary

u5CMS NG lays out phones, tablets and narrow windows with CSS. The script that turned a classic page into a "web app" (`jsmobilespecific`, with a helper loaded from another server) is no longer loaded by NG pages. The update reads the styles your site set in that script and writes them as rules into a new code object, `cssresponsive`. The navigation opens from a bar at the top that works without JavaScript.

**For** site owners and designers. **Applies to** visitor pages served by NG; the classic front controller keeps the mobile script. **Result** wide windows look exactly as before, smaller ones follow the window.

![The stock design on a phone, on a tablet and in a small laptop window.](../images/ng/responsive.png)

## What changes for visitors

| Situation | Classic u5CMS 12.10 | u5CMS NG |
| --- | --- | --- |
| Decision for the small-screen layout | Width of the device's screen, read by a script | Width of the window, by CSS media query; the layout follows when a window is resized or a tablet is turned |
| First paint on a phone | The page is hidden until a helper script from another server has loaded and rewritten it, for up to 3.3 seconds | The page appears in its final layout |
| Without JavaScript, or when the helper cannot be reached | Wide layout on the phone | Small-screen layout, navigation included |
| Navigation | Menu built by script; a subpage appears after its parent page has been loaded | Bar at the top that stays in view; opens with a tap, with Space or Enter; Escape closes; while it is open, Tab and screen readers stay inside it. Every level is within reach: a switch beside a page opens its subpages in place, without loading a page and without JavaScript. Links and switches are at least 44 pixels high |
| Languages | Small links in the header | The same links, and a row of buttons below the navigation |
| Search | Magnifier added by script | Magnifier in the bar, leading to the search page |
| Images, video, tables, forms | Widths set by script after measuring | Images and players never exceed the column; a wide table scrolls in its own frame; fields end at the column |
| Window between the small-screen threshold and the design width (stock design: 1000 to 1346 pixels) | Page scrolls sideways | Stock design: the columns follow the window, below 1141 pixels the news column moves under the text |
| Wide window | — | Pixel-identical to the classic page |
| Printing | The wide layout, scaled to the paper | The one-column layout without the bar, because paper is a narrow window |
| "Desktop view" on a phone | Symbol in the menu, cookie `u5cmsfrcthsvw` | Link below the navigation, same cookie; a button leads back |
| A page with an element `id="nevermobile"` | Not converted | Not converted |
| Editor preview at phone width | Showed the wide layout | Shows the small-screen layout, because the preview is a window of that width |

![The navigation opened from the bar on a phone: all levels of the navigation, the current page marked, a link to the desktop view below.](../images/ng/responsive-navigation.png)

## What the update does

The step `responsive-layout` of `r/runonce.php` runs once, when no object `cssresponsive` exists.

| Your site | Result | Small screens after the update |
| --- | --- | --- |
| Stock mobile script of any release since 12.7 | `cssresponsive` with the stock design: fluid below 1347 pixels, one column below 1000 pixels. Switched **on**. | Responsive |
| Mobile script with your own style settings (colours, heights, hidden elements, another threshold) | Each setting becomes a CSS rule inside `@media (max-width: <threshold − 1>px)`. Switched **on**. | Responsive, with your settings |
| Mobile script that also contains other code (own functions, event handlers, content changes, computed values) | The style settings are translated, the other statements are listed at the end of the object and in the update report (status `warning`). Switched **off**. | Unchanged: the classic script stays in charge until you switch |
| Mobile view disabled (`u5cmsswitchtowebappifscreennarrowerthan = 0`), or the template does not load the script | `cssresponsive` is created switched **off**. | Unchanged |
| Template with `<body … data-u5-layout="responsive">` | Nothing is created. | Your template's own responsive design |

The update changes neither the template nor `jsmobilespecific`. A second run leaves an existing `cssresponsive` alone, also one you edited or archived.

### How a script setting becomes a rule

```js
if (document.getElementById('header')) {
    document.getElementById('header').style.height = '90px';
}
e = document.getElementById('header').getElementsByTagName('img');
for (i = 0; i < e.length; i++) e[i].style.width = '40%';
if (document.getElementById('checkboxlang')) content.style.marginTop = '111px';
```

```css
@media (max-width: 999px) {
  .u5r #header { height: 90px !important; }
  .u5r #header img { width: 40% !important; }
  .u5r:has(#checkboxlang) #content { margin-top: 111px !important; }
}
```

Translated rules carry `!important` because a style set by script outranks every stylesheet, and the rule must keep that rank. Styles of the former web-app menu (`webapp_mona…`) have no counterpart: its colours and type size become settings of the navigation bar (`--u5r-bar-background`, `--u5r-accent`, `--u5r-nav-font-size`), its margins and paddings are listed in a comment at the end of the object.

## Switch and adjust

| Task | Do this |
| --- | --- |
| See the state | **System** in the NG backend, line **Small screens**. |
| Switch between the responsive layout and the classic mobile script | **System › Use the classic mobile script / Use the responsive layout**. The button rewrites the first line of `cssresponsive` and saves it as an ordinary version. |
| Switch by hand | Edit the code object `cssresponsive` in either backend: `u5ng-responsive: on` or `off` in its first line. |
| Change the width below which the general small-screen rules apply | `breakpoint: 999px` in the same line. Use the same number in the object's `@media (max-width: …)` rules. |
| Change the look on small screens | Edit the rules in `cssresponsive`. Start each selector with `.u5r`; a rule there wins over the general rule with the same selector. |
| Change the bar | Set the custom properties on `.u5r`: `--u5r-bar-background`, `--u5r-bar-color`, `--u5r-accent`, `--u5r-nav-background`, `--u5r-nav-color`, `--u5r-nav-font-size`, `--u5r-bar-height`, `--u5r-max` (widest column, default 46rem). |
| Keep one page in the wide layout | Put `[h:]<span id="nevermobile"></span>[:h]` on the page, as before. |
| Keep the whole site on the classic script regardless of the object | `$u5ng_layout = 'classic';` in `config.php` or `config.ng.php`. |
| See what your mobile script contains | **System › Small screens** reads `jsmobilespecific` each time the view opens: stock script or number of translatable style settings, the settings of the former menu that have no counterpart, and the statements that are not styles. |
| Translate the mobile script again, for example after you removed a function from it | **System › Small screens › Translate again**. The rules in `cssresponsive` are replaced by a new translation; the present rules stay available under **Versions**. |
| Review a translation that was switched off | Open `cssresponsive`, read the list at its end, move what those statements did into CSS or into a script of your own, then set `on`. |

## Find content that does not fit

| Task | Do this | Result |
| --- | --- | --- |
| Check the page you are editing | **Preview › Mobile** (390 pixels) or **Tablet** (820 pixels) | Beside the buttons: `fits 390px`, or what sticks out and by how much, for example `div#fixedbox (+556px)`. The hint follows your typing. |
| See one page as phone, tablet and desktop at once | **Preview › All widths** | Three windows of 390, 820 and 1280 pixels side by side, showing the page as it stands in the editor, each with its fit hint. Escape closes. |
| Check the whole site | **System › Small screens › Check all pages at phone width**, or **… at tablet width** | Every page is loaded in a window 360 (tablet: 820) pixels wide. Pages with content wider than the screen are listed with the element and a link to the editor. |

![All widths: the page being edited as phone, tablet and desktop side by side.](../images/ng/all-widths.png)

A table or an album that scrolls in its own frame counts as fitting. The usual finding is a fixed width that an author wrote into a page (`style="width:900px"`): replace it with `max-width`.

![System, card Small screens: state, switch and the result of checking all pages at phone width.](../images/ng/fitcheck.png)

## What NG adds to a page

When `cssresponsive` says `on`, NG adds to each page:

| Addition | Purpose |
| --- | --- |
| `class="u5r"` on `<html>` | Prefix of every responsive rule, so that it outranks the desktop rule for the same element |
| `<meta name="theme-color" … media="(max-width: 999px)">` | Phones tint their own bars with the colour of the navigation bar (`--u5r-bar-background` in `cssresponsive`). Left out when the template names a theme colour itself. |
| `<link … href="css/u5ng-responsive.css" media="(max-width: 999px)">` | General rules: navigation bar, images, players, tables, forms |
| `<link … href="r/cssresponsive.css">` | Your site's rules |
| Checkbox `#u5r-toggle`, bar `#u5r-bar`, navigation `#u5r-nav` at the start of `<body>` | The small-screen navigation; hidden in wide windows. It repeats the markup of `{{{navigation}}}` with a switch (`.u5r-sub`) for each branch, the links of `{{{languages}}}` (`#u5r-langs`) and the link to the desktop view (`#u5r-tools`). |
| A stub in place of `<script src="r/jsmobilespecific.css">` | Defines `u5mkmobile()` as an empty function and `u5cmsswitchtowebapp` as `false`, so that templates and pages that refer to them keep working |
| `style="width:min(100%,Wpx);height:auto;aspect-ratio:W/H"` on video, audio and embedded players | The configured size becomes the preferred maximum size |

Nothing is added to a page with `id="nevermobile"`, and nothing while the visitor has chosen the desktop view.

## Limits

| Limit | What to do |
| --- | --- |
| The translation reproduces the settings of your script, not the pixels of the former web app: the menu is the new bar, and the page is not rewritten. | Compare your pages in **Preview › Mobile** after the update and adjust `cssresponsive`. |
| Content with a fixed pixel width that you wrote yourself (`<div style="width:900px">`) stays that wide and is cut off at the edge of the screen. | Use `max-width` or a percentage. |
| `?mobile=on` no longer forces the small-screen layout in a wide window. | Narrow the window, or use **Preview › Mobile**. |
| A site script that tested `u5cmsswitchtowebapp` finds it `false`. | Use `window.matchMedia('(max-width: 999px)').matches`. |
| The intermediate, fluid layout exists for the stock design. A translated site has its small-screen layout and its unchanged wide layout. | Add `@media` rules for the widths in between to `cssresponsive`. |
| The rule that stops the page behind the open navigation from scrolling, and rules for settings that depended on another element, use `:has()`. | Supported by browsers released since December 2023; older browsers show the navigation without that refinement. |
| Verified in two engines: Chromium, and WebKit as WebKitGTK 2.52 (the engine family of Safari, not Safari itself). Firefox has not been run; its test build could not be obtained in the test environment. | Check your site in Firefox and on an iPhone before you announce it. |

## How it was checked

| Check | Result |
| --- | --- |
| Reader for the mobile script: stock scripts of three generations, changed styles, scripts with other code, broken input | 32 checks |
| Update step on an installed site: nine situations including a second run and an edited object | 14 checks |
| After copying NG over the standard seed: every page, with the comparison corpus, at ten widths from 320 to 1346 pixels | 288 page views, nothing sticks out of the window |
| Wide windows (1440 and 1347 pixels) against the untouched classic installation; search and sitemap are compared as markup | 21 pages at each width, all pixel-identical |
| Navigation without JavaScript (all levels, languages), keyboard and focus, theme colour, scrolling, wide content, desktop view, `nevermobile`, switch, print | 37 checks |
| The same browser test after copying NG over a site with its own mobile styles (threshold 900, changed header height) | 192 page views below its breakpoint of 899 pixels: the window does not scroll sideways, content and navigation fit; 21 pages at each wide width pixel-identical |
| A second engine, WebKitGTK 2.52, after the copy-over: every page at seven widths, wide pages pixel-compared with the classic installation in the same engine, the navigation without page scripts (opens, all levels, stays in view, `:has()`), wide content | Standard seed: 12 checks, nothing sticks out, all compared pages pixel-identical. Same result for a site with its own mobile styles. |
| Backend: fit hint in the preview, check of all pages at phone and tablet width, live reading of the mobile script, translate again, tablet preview, all widths, switch | Part of the backend browser test, 70 checks |
| The same browser test after copying NG over the conference seed | 336 page views, 25 pages at each wide width, all checks passed |

[Architecture and tests](architecture.md#run-the-tests) gives the commands.
