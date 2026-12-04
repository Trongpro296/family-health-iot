const SELECTOR = 'button:not(:disabled), input:not(:disabled), select:not(:disabled), textarea:not(:disabled), a[href], summary, [tabindex]:not([tabindex="-1"])';

export function visibleFocusTargets(root) {
  return [...root.querySelectorAll(SELECTOR)].filter((element) => {
    if (element.tabIndex < 0 || element.closest('[hidden], [inert], [aria-hidden="true"]')) return false;
    for (let node = element; node && node !== root; node = node.parentElement) {
      const style = getComputedStyle(node);
      if (style.display === 'none' || style.visibility === 'hidden') return false;
      if (node.parentElement?.matches('details:not([open])') && node.tagName !== 'SUMMARY') return false;
    }
    return true;
  });
}

// Isolate only siblings along the modal's ancestry; never hide its own ancestors.
export function activateModalFocus(root, onClose, returnTarget = document.activeElement) {
  const isolated = [];
  for (let branch = root; branch?.parentElement; branch = branch.parentElement) {
    for (const sibling of branch.parentElement.children) {
      if (sibling !== branch && !sibling.hasAttribute('inert') && !sibling.hasAttribute('data-modal-backdrop')) {
        sibling.setAttribute('inert', '');
        isolated.push(sibling);
      }
    }
    if (branch.parentElement === document.body) break;
  }
  const oldOverflow = document.body.style.overflow;
  document.body.style.overflow = 'hidden';
  const focusFirst = () => (visibleFocusTargets(root)[0] || root).focus();
  const onKeyDown = (event) => {
    if (event.key === 'Escape') {
      event.preventDefault();
      onClose();
    } else if (event.key === 'Tab') {
      const targets = visibleFocusTargets(root);
      const current = targets.indexOf(document.activeElement);
      event.preventDefault();
      const next = current < 0 ? (event.shiftKey ? targets.length - 1 : 0) : (current + (event.shiftKey ? -1 : 1) + targets.length) % targets.length;
      (targets[next] || root).focus();
    }
  };
  const onFocus = (event) => {
    if (!root.contains(event.target)) focusFirst();
  };
  document.addEventListener('keydown', onKeyDown);
  document.addEventListener('focusin', onFocus);
  focusFirst();
  return () => {
    document.removeEventListener('keydown', onKeyDown);
    document.removeEventListener('focusin', onFocus);
    isolated.forEach((element) => element.removeAttribute('inert'));
    document.body.style.overflow = oldOverflow;
    if (returnTarget?.isConnected) returnTarget.focus();
  };
}
