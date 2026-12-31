import { openDialog } from '../dialogs.js';
import { dayGradient } from '../sky.js';
import { THEMES, themeName } from '../themes.js';

function choice([name, theme]) {
  return `<li><label><input type="radio" name="theme" value="${name}" ${name === themeName() ? 'checked' : ''}>
    <span>${theme.label}</span><i style="background:${dayGradient(theme)}"></i></label></li>`;
}

export function openThemePicker(choose) {
  const dialog = openDialog(`<h1>Theme</h1><form method="dialog"><ul>${Object.entries(THEMES).map(choice).join('')}</ul>
    <div class="row single"><button class="primary" autofocus>Close</button></div></form>`, 'themes');
  dialog.addEventListener('click', async (event) => {
    if (!event.target.matches('[name=theme]')) return;
    await choose(event.target.value);
    dialog.querySelector(`[value="${themeName()}"]`).checked = true;
  });
}
