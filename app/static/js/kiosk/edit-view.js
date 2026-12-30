import { escapeHtml } from '../html.js';
import { skyStyle } from '../sky.js';
import { formatTime, periodOf } from '../time.js';
import { callRow } from './main-view.js';
import { draftIsDirty, draftProblem, editedCalls, isNewCall, state, touchscreenSounds } from './state.js';
import { tape } from './tape.js';

const SOUNDS_THAT_FIT = 7;
const NUDGES_BEFORE = [[-5, 'Five minutes earlier'], [-1, 'One minute earlier']];
const NUDGES_AFTER = [[1, 'One minute later'], [5, 'Five minutes later']];

const nudgeButtons = (nudges) => nudges.map(([minutes, label]) => `<button data-action="nudge" data-value="${minutes}" aria-label="${label}">
  ${minutes > 0 ? '+' : '−'}${Math.abs(minutes)}</button>`).join('');

export const timeReadout = (minutes) => `${formatTime(minutes)} <small>${periodOf(minutes)}</small>`;

function picker() {
  const calls = editedCalls();
  const rows = calls.map((call, i) => `<li><button data-action="pick" data-value="${i}" style="${skyStyle(call.minutes)}"
    ${i === state.selected ? 'aria-current="true"' : ''}>${callRow(call)}</button></li>`);
  const empty = '<li class="empty">No calls yet. Add the first one.</li>';
  return `<div class="picker"><div class="picker-top">
      <button class="which" data-action="schedules"><b>${escapeHtml(state.editing)}</b>
        <span>${state.editing === state.status.inUse ? 'In use' : 'Not in use'}</span></button>
      <button data-action="add">Add call</button></div>
    <ol class="rows" data-scroll>${calls.length ? rows.join('') : empty}</ol></div>`;
}

function soundChoices() {
  const keys = touchscreenSounds();
  const buttons = keys.map((key) => `<button data-action="sound" data-value="${escapeHtml(key)}"
    aria-pressed="${state.draft.sound === key}">${escapeHtml(state.sounds[key].label)}</button>`).join('');
  const listen = `<button class="listen" data-action="listen">${state.status.playing ? 'Stop' : 'Listen'}</button>`;
  if (keys.length <= SOUNDS_THAT_FIT) return `<div class="choose">${buttons}${listen}</div>`;
  return `<div class="choose-with-listen"><div class="choose many" data-scroll>${buttons}</div>${listen}</div>`;
}

function footer() {
  const problem = draftProblem();
  const canSave = draftIsDirty() && !problem;
  return `<div class="foot"><button data-action="remove">${isNewCall() ? 'Cancel' : 'Delete call'}</button>
    <p class="note" role="status">${escapeHtml(problem)}</p>
    <button class="primary" data-action="save" ${canSave ? '' : 'disabled'}>${isNewCall() ? 'Add call' : 'Save changes'}</button></div>`;
}

function editor() {
  const { draft } = state;
  if (!draft) return '<section></section>';
  return `<section class="editor">
    <button class="field-name" data-action="name"><span>Name</span>
      <b class="${draft.name ? '' : 'placeholder'}">${escapeHtml(draft.name || 'Tap to name this call')}</b></button>
    ${tape()}
    <div class="fine">${nudgeButtons(NUDGES_BEFORE)}<b>${timeReadout(draft.minutes)}</b>${nudgeButtons(NUDGES_AFTER)}</div>
    ${soundChoices()}${footer()}</section>`;
}

export const editView = () => `<main class="split">${picker()}${editor()}</main>`;
