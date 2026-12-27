import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { chromium } from 'playwright-core'

const [base, executablePath] = process.argv.slice(2)
const browser = await chromium.launch({ executablePath, headless: true })
const page = await browser.newPage({ viewport: { width: 1280, height: 800 } })
const errors = []
page.on('pageerror', error => errors.push(error.message))
page.on('console', message => {
  if (message.type() !== 'error') return
  // mdBook 0.4.40 registers an unload handler that Chromium can reject.
  const mdbookUnload = message.location().url === `${base}/book/book.js`
    && message.text() === 'Permissions policy violation: unload is not allowed in this document.'
  if (!mdbookUnload) errors.push(message.text())
})
page.on('response', response => {
  if (response.url().startsWith(base) && response.status() >= 400)
    errors.push(`${response.status()} ${response.url()}`)
})
page.on('requestfailed', request => {
  if (request.url().startsWith(base) && request.failure()?.errorText !== 'net::ERR_ABORTED')
    errors.push(`${request.failure()?.errorText} ${request.url()}`)
})

const bookPages = [
  'overview', 'registry', 'deposit', 'transition', 'evidence', 'integration',
]
const slides = [
  { title: 'Standalone registry', clicks: 0 },
  { title: 'Two contracts, two owners', clicks: 3, diagram: true },
  { title: 'A registry read returns one word', clicks: 2, code: 'registry-read',
    highlights: ['pop', 'push 4', 'push 0'] },
  { title: 'Grant and revoke a registry writer', clicks: 2, code: 'registry-authority',
    highlights: ['%size(68)', 'push 4', 'push 36'] },
  { title: 'A registry write checks the caller', clicks: 2, code: 'registry-write',
    highlights: ['pop', 'caller', 'push 36'] },
  { title: 'The deposit interprets registry words', clicks: 3, diagram: true },
  { title: 'Direct deposit admits an unused key', clicks: 2, code: 'deposit-direct',
    highlights: ['%size(DEPOSIT_SIZE + PROOF_SIZE)', '%lookup', '%digest'] },
  { title: 'Preregistration stores the commitment', clicks: 2, code: 'deposit-preregister',
    highlights: ['%size(1 + SETTINGS_SIZE + PROOF_SIZE)', '%lookup', '%verify(1 + SETTINGS_SIZE)'] },
  { title: 'Finalisation matches the commitment', clicks: 2, code: 'deposit-finalize',
    highlights: ['%size(DEPOSIT_SIZE)', 'push DIGEST', 'fund_deposit:'] },
  { title: 'Top-up reads occupied state', clicks: 2, code: 'deposit-top-up',
    highlights: ['%size(TOP_UP_SIZE)', '%lookup', '%fund(TOP_UPS, TOP_UP_SIZE, 1)'] },
  { title: 'One receipt path, two batches', clicks: 3, diagram: true,
    requestNames: ['DepositRequest', 'DepositRequests', 'TopUpRequest', 'TopUpRequests'] },
  { title: 'Coverage, cutoff, then admission', clicks: 3, diagram: true },
  { title: 'Commissioned offline EL fork split', clicks: 0 },
  { title: 'Enable clears the new inhibitor', clicks: 2, code: 'deposit-enable',
    highlights: ['%size(1)', 'push 0', 'reset:'] },
  { title: 'Preserve the parent commitment', clicks: 3, diagram: true,
    requestNames: ['heze.DepositRequests'] },
  { title: 'Review the measured fixture paths', clicks: 0 },
  { title: 'Compare selected execution paths', clicks: 0 },
  { title: 'Theorems cover typed transitions', clicks: 0 },
  { title: 'Five corpora passed native offline replay', clicks: 0 },
  { title: 'Offline Lighthouse recovery', clicks: 0 },
  { title: 'Reviewed offline builder candidate', clicks: 0 },
  { title: 'What remains before activation', clicks: 0 },
]

const lazyScript = /\/slides\/assets\/(?:slidev\/)?md-[\w-]+\.js$/

async function checkSlides(viewport, portrait) {
  await page.setViewportSize(viewport)
  let secondSlideModule
  for (const [index, slide] of slides.entries()) {
    const number = index + 1
    const assets = []
    const collect = response => {
      if (lazyScript.test(response.url())) assets.push(response)
    }
    page.on('response', collect)
    try {
      await page.goto(`${base}/slides/?preview-check=${portrait}-${number}#/${number}`)
      const layout = page.locator(`#slide-content .slidev-page-${number} .slidev-layout`)
      await layout.getByRole('heading', { name: slide.title, exact: index !== 0 }).waitFor()
      await page.locator('#slidev-goto-dialog').waitFor({ state: 'hidden' })
      assert.ok(assets.length, `No lazy slide modules requested for slide ${number}`)
      for (const response of assets) {
        assert.ok(response.ok(), response.url())
        assert.match(response.headers()['content-type'], /javascript/)
        if (number === 2) {
          const module = await page.request.get(response.url())
          assert.ok(module.ok(), response.url())
          if ((await module.text()).includes('Checked external calls'))
            secondSlideModule = response.url()
        }
      }
      if (slide.requestNames) {
        assert.deepEqual(await layout.locator('code').allTextContents(), slide.requestNames)
      }
      if (slide.code) {
        const expected = await readFile(new URL(`../generated/${slide.code}.txt`, import.meta.url), 'utf8')
        const lines = await layout.locator('code .line').allTextContents()
        assert.equal(lines.join('\n').trimEnd(), expected.trimEnd(), slide.code)
        assert.match(await layout.locator('.provenance').innerText(), /08b6bd57e179036757341c9685ce4def84101514/)
      }
      for (let click = 0; click <= slide.clicks; click++) {
        if (click) {
          if (slide.code) {
            await layout.getByRole('button', { name: 'Forward' }).click()
          } else if (portrait) {
            await page.getByRole('button', { name: 'Go to next slide' }).click()
          } else {
            await page.keyboard.press('ArrowRight')
          }
          await page.waitForURL(url => url.hash === `#/${number}?clicks=${click}`)
        }
        if (slide.code) {
          const selected = await layout.locator('code .line.highlighted').allTextContents()
          assert.equal(selected[0]?.trim(), slide.highlights[click], `Slide ${number} step ${click}`)
          assert.equal(await layout.locator('[data-step]:not(.slidev-vclick-hidden)').count(), click + 1)
        }
        if (slide.diagram) {
          const revealed = layout.locator('section:not(.slidev-vclick-hidden)')
          assert.equal(await revealed.count(), Math.min(3, click + 1))
          assert.equal(await layout.locator('.callout:not(.slidev-vclick-hidden)').count(), Number(click === 3))
        }
        assert.ok(await layout.evaluate((element, portrait) => {
          const style = getComputedStyle(element)
          const fitsWidth = element.scrollWidth <= element.clientWidth + 2
          return fitsWidth && (portrait
            ? parseFloat(style.fontSize) >= 16 && style.overflowY === 'auto'
            : element.scrollHeight <= element.clientHeight + 2)
        }, portrait), `Slide ${number} step ${click} does not fit ${viewport.width}px viewport`)
      }
      if (slide.code) {
        const controls = layout.getByRole('navigation', { name: 'Walkthrough steps' })
        assert.ok(await controls.getByRole('button', { name: 'Forward' }).isDisabled())
        await controls.getByRole('button', { name: 'Back' }).click()
        await page.waitForURL(url => url.hash === `#/${number}?clicks=1`)
        assert.equal((await layout.locator('code .line.highlighted').first().textContent()).trim(), slide.highlights[1])
        await controls.getByRole('button', { name: 'Reset' }).click()
        await page.waitForURL(url => url.hash === `#/${number}`)
        assert.equal((await layout.locator('code .line.highlighted').first().textContent()).trim(), slide.highlights[0])
        assert.ok(await controls.getByRole('button', { name: 'Back' }).isDisabled())
        await controls.getByRole('button', { name: 'Forward' }).click()
        await page.waitForURL(url => url.hash === `#/${number}?clicks=1`)
        await controls.getByRole('button', { name: 'Forward' }).click()
        await page.waitForURL(url => url.hash === `#/${number}?clicks=2`)
      }
      if (number < slides.length) {
        await page.evaluate(() => document.activeElement?.blur())
        await page.keyboard.press('ArrowRight')
        await page.waitForURL(url => url.hash === `#/${number + 1}`)
        await page.locator(`#slide-content .slidev-page-${number + 1} h1`).waitFor()
      }
      console.log(`${viewport.width}px: slide ${number}, ${slide.clicks + 1} states, lazy modules loaded`)
    } finally {
      page.off('response', collect)
    }
  }
  return secondSlideModule
}

async function checkRecovery(moduleUrl, persistent) {
  assert.ok(moduleUrl, 'Expected a hashed lazy module for slide 2')
  const fresh = await browser.newPage()
  const target = `${base}/slides/#/2`
  const requests = [0, 0]
  let documents = 0
  await fresh.route('**/*', route => {
    const request = route.request()
    if (request.resourceType() === 'document' && new URL(request.url()).pathname === '/slides/')
      documents++
    if (request.url() !== moduleUrl) return route.continue()

    const afterReload = documents >= 2
    requests[Number(afterReload)]++
    return !afterReload || persistent
      ? route.fulfill({ status: 404, contentType: 'text/plain', body: 'Injected missing chunk' })
      : route.continue()
  })

  try {
    await fresh.goto(target, { waitUntil: 'commit' })
    if (persistent) {
      await fresh.getByText('Failed to fetch this slide.', { exact: false }).waitFor()
    } else {
      await fresh.locator('#slide-content').getByRole('heading', { name: slides[1].title }).waitFor()
    }
    assert.ok(requests.every(count => count >= 1), JSON.stringify({ documents, requests }))
    assert.equal(documents, 2)
    assert.equal(fresh.url(), target)
    console.log(`Injected slide 2 404: ${persistent ? 'persistent error after one retry' : 'same slide recovered after one reload'}`)
  } finally {
    await fresh.close()
  }
}

async function checkImages(scope) {
  for (const image of await scope.locator('img').all()) {
    await image.scrollIntoViewIfNeeded()
    assert.ok(await image.evaluate(async element => {
      await element.decode()
      return element.naturalWidth > 0 && element.getBoundingClientRect().width > 0
    }), 'Expected a visible decoded image')
  }
}

try {
  for (const chapter of bookPages) {
    const response = await page.goto(`${base}/book/${chapter}.html`)
    assert.ok(response?.ok(), chapter)
    const main = page.locator('main')
    assert.doesNotMatch(await main.innerText(), /\{\{#include/)
    await checkImages(main)
    if (chapter === 'transition') {
      assert.deepEqual(await main.locator('table code').allTextContents(),
        ['DepositRequest', 'DepositRequests', '0x09', 'TopUpRequest', 'TopUpRequests', '0x0a'])
      for (const name of ['heze.DepositRequest', 'heze.DepositRequests'])
        assert.equal(await main.getByText(name, { exact: true }).count(), 1)
    }

    const links = await main.locator('a[href]').evaluateAll(
      anchors => anchors.map(anchor => anchor.href)
    )
    for (const link of new Set(links.filter(link => link.startsWith(`${base}/`)))) {
      const target = new URL(link)
      const result = await page.request.get(target.origin + target.pathname + target.search)
      assert.ok(result.ok(), link)
      if (target.hash) {
        const linkedPage = await browser.newPage()
        await linkedPage.goto(target.href)
        const id = decodeURIComponent(target.hash.slice(1))
        assert.ok(await linkedPage.evaluate(id => document.getElementById(id) !== null, id), link)
        await linkedPage.close()
      }
    }
    console.log(`Book chapter and local links: ${chapter}`)
  }

  // Disable the browser cache so direct links also exercise cold module loads.
  await page.route('**/*', route => route.continue())
  const secondSlideModule = await checkSlides({ width: 1280, height: 800 }, false)
  await checkSlides({ width: 390, height: 844 }, true)
  const book = page.locator('#slide-content').getByRole('link', { name: /Open the companion book/ })
  assert.equal(await book.getAttribute('href'), '/book/index.html')
  assert.ok((await page.request.get(`${base}/book/index.html`)).ok())
  await checkRecovery(secondSlideModule, false)
  await checkRecovery(secondSlideModule, true)
  assert.deepEqual(errors, [])
} finally {
  await browser.close()
}
