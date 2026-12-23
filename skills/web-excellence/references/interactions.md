# Interactions and UX laws

A catalogue to choose from. Each one must answer "what does this tell the user?"; if nothing, leave it out.

## For all of them

- Animate `transform`, `opacity`, `filter` and `clip-path`; keep layout properties out of the frame loop.
- Short: about 100-200 ms for feedback, 200-400 ms for transitions. Never make the user wait for an animation; they must be interruptible.
- `prefers-reduced-motion: reduce` removes movement, not information: the state change stays visible.
- Sound, color or motion is never the only signal. Announce status changes to screen readers (`role="status"`).
- Search Modern Web Guidance for each one you build; the "start from" column is a hint, not the answer.

## Micro-interactions and feedback

| Name | What it does | Start from | Watch out |
| --- | --- | --- | --- |
| **Toggle squash** | The switch thumb stretches and squashes while changing state. | CSS transitions, `scale`, spring `linear()` easing | Keep a real checkbox or `role="switch"`. |
| **Hold to confirm** | A critical or irreversible action needs the button held for about 2 s, with a visible fill. | Pointer events, animated `clip-path` | Keyboard hold must work; release, leave and `pointercancel` abort; say "hold to delete" in the label. Offer undo instead when the action can be undone. |
| **Pulse to confirm** | A brief scale or brightness pulse says the action worked. | Web Animations API | Once, never looping; pair with a status message. |
| **Magnetic button** | The button leans toward the nearing cursor. | `pointermove` + `requestAnimationFrame`, `translate` | Only `(hover: hover) and (pointer: fine)`; a few pixels; the hit area does not move away. |
| **Button to progress** | Submit morphs into a progress indicator, then success or error, in place. | View Transitions or a width/`clip-path` transition | Block double submit; keep focus; real progress only if it is real; error allows retry. |
| **Velocity tilt** | Cards or badges tilt with the speed and direction of scroll or cursor. | `requestAnimationFrame`, 3D `rotate` | Clamp the angle, settle to zero; keep text readable. |
| **Rubber band past the edge** | Elastic bounce past the end of a list says there is no more. | Native overscroll first; `overscroll-behavior` | Do not hijack native scrolling to fake it. |

## Transitions and visual continuity

| Name | What it does | Start from | Watch out |
| --- | --- | --- | --- |
| **Tap pill glide** | The active-tab pill slides to the new option. | View Transitions or anchor positioning | Keep `aria-selected` / `aria-current` correct. |
| **Skeleton handoff** | Skeleton fades softly into real content. | Same reserved dimensions, crossfade | No layout shift; no skeleton flash for near-instant loads. |
| **Origin aware menu** | Menu opens and closes from the button that made it. | Popover, anchor positioning, `transform-origin`, `@starting-style` | Origin follows the side it flips to; Escape closes and returns focus. |
| **Search expand** | The search icon grows into the input, without a reload. | `interpolate-size` or `clip-path` | Move focus to the input; Escape collapses; it is a labelled button before. |
| **Expand the same element** | The clicked card grows into the detail view instead of a new modal. | View Transitions with `view-transition-name` | Manage focus, Back button and a shareable URL. |
| **Crossfade icons with blur** | Menu becomes X through a crossfade and a short blur. | `opacity` + `filter: blur()` | The accessible name changes too. |
| **Reveal with masks** | Text or images are uncovered by an animated mask, not a flat fade. | `clip-path`, `mask-image`, scroll-driven animations | Content stays visible without JavaScript or support; never delay the LCP element. |
| **Stage the focus** | Background dims or blurs gradually behind a dialog or panel. | `<dialog>`, `::backdrop`, `backdrop-filter` | Inert background and focus handling; large blurs are costly on mobile. |

## UX laws

| Law | Says | So |
| --- | --- | --- |
| **Fitts** | Time to reach a target depends on its size and distance. | Frequent, important controls are big and near: thumb reach on mobile, screen edges on desktop. Destructive ones are not next to them. |
| **Hick** | Decision time grows with the number and complexity of choices. | Cut superfluous options, group the rest, highlight one primary action, disclose progressively. |
| **Doherty threshold** | Flow holds when the system answers within 400 ms. | Respond at once (pressed state, optimistic update with rollback); anything longer shows progress. |
