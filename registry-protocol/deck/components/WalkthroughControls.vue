<template>
  <nav class="walkthrough-controls" aria-label="Walkthrough steps" @pointerdown.stop>
    <button type="button" :disabled="$clicks === 0" @click.stop="$nav.go($page, $clicks - 1)">
      Back
    </button>
    <button type="button" :disabled="$clicks >= 2" @click.stop="$nav.go($page, $clicks + 1)">
      Forward
    </button>
    <button type="button" :disabled="$clicks === 0" @click.stop="$nav.go($page, 0)">
      Reset
    </button>
    <output aria-live="polite">{{ $clicks + 1 }} / 3</output>
  </nav>
</template>
