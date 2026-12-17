#!/usr/bin/env python3
"""Browser acceptance for the static redesign; run against its local HTTP server."""
from __future__ import annotations
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:18765"
ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
PAGES = ["/", "/resources.html", "/share.html"] + [f"/lessons/{i:02d}.html" for i in range(1, 11)]
WIDTHS = [320, 375, 768, 1440]
results = {"layout": [], "interactions": {}, "media": {}, "images": [], "responsive": [], "errors": []}

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/chromium", headless=True, args=["--no-sandbox"])
    for width in WIDTHS:
        for path in PAGES:
            page = browser.new_page(viewport={"width": width, "height": 920}, device_scale_factor=1)
            page.route("**/media/*.mp4*", lambda route: route.abort())
            page_errors = []
            page.on("pageerror", lambda error: page_errors.append(str(error)))
            response = page.goto(BASE + path, wait_until="domcontentloaded")
            page.wait_for_function("Array.from(document.images).every(image => image.complete)", timeout=5000)
            page.wait_for_timeout(100)
            metrics = page.evaluate("""() => ({
              viewport: innerWidth,
              documentWidth: document.documentElement.scrollWidth,
              bodyWidth: document.body.scrollWidth,
              bodyFont: getComputedStyle(document.body).fontSize,
              title: document.title,
              overflowing: [...document.querySelectorAll('body *')].map(el => {
                const r = el.getBoundingClientRect();
                return {tag:el.tagName, id:el.id, cls:typeof el.className==='string'?el.className:'', left:Math.round(r.left), right:Math.round(r.right)};
              }).filter(x => x.right > innerWidth + 1 || x.left < -1).slice(0,8),
              images: [...document.images].map(image => {
                const r=image.getBoundingClientRect(), style=getComputedStyle(image);
                return {src:new URL(image.currentSrc).pathname, loaded:image.complete && image.naturalWidth > 0,
                  naturalWidth:image.naturalWidth, naturalHeight:image.naturalHeight,
                  width:r.width, height:r.height, objectFit:style.objectFit};
              })
            })""")
            results["layout"].append({"path": path, "width": width, "status": response.status if response else None, **metrics, "pageErrors": page_errors})
            if response is None or response.status != 200:
                results["errors"].append(f"HTTP failure {path} at {width}px")
            if metrics["documentWidth"] > width or metrics["bodyWidth"] > width:
                results["errors"].append(f"horizontal overflow {path} at {width}px: {metrics['documentWidth']}px")
            for image in metrics["images"]:
                source_ratio = image["naturalWidth"] / image["naturalHeight"] if image["naturalHeight"] else 0
                box_ratio = image["width"] / image["height"] if image["height"] else 0
                preserves_ratio = image["objectFit"] == "contain" or abs(source_ratio - box_ratio) <= .02
                result = {"path": path, "viewport": width, **image, "preservesRatio": image["loaded"] and preserves_ratio}
                results["images"].append(result)
                if not result["preservesRatio"]:
                    results["errors"].append(f"image stretched or missing: {path} at {width}px ({image['src']})")
            if width <= 900 and path == "/":
                columns = page.locator(".hero-grid").evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length")
                results["responsive"].append({"path": path, "width": width, "columns": columns, "mobileFirstStack": columns == 1})
                if columns != 1:
                    results["errors"].append(f"homepage hero should stack at {width}px")
            if width <= 900 and path == "/lessons/01.html":
                columns = page.locator(".lesson-workspace").evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length")
                results["responsive"].append({"path": path, "width": width, "columns": columns, "mobileFirstStack": columns == 1})
                if columns != 1:
                    results["errors"].append(f"lesson workspace should stack at {width}px")
            if width == 1440 and path in ("/", "/lessons/01.html"):
                selector = {"/": ".hero-grid", "/lessons/01.html": ".lesson-workspace"}[path]
                columns = page.locator(selector).evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length")
                results["responsive"].append({"path": path, "width": width, "columns": columns, "desktopGrid": columns == 2})
                if columns != 2:
                    results["errors"].append(f"desktop layout should use two columns: {path}")
            if page_errors:
                results["errors"].extend(f"page error {path}: {error}" for error in page_errors)
            if path == "/" and width == 1440:
                EVIDENCE.mkdir(exist_ok=True)
                page.screenshot(path=str(EVIDENCE / "homepage-desktop.png"), full_page=False, animations="disabled")
            if path == "/" and width == 375:
                EVIDENCE.mkdir(exist_ok=True)
                page.screenshot(path=str(EVIDENCE / "homepage-mobile.png"), full_page=False, animations="disabled")
            if path == "/lessons/01.html" and width == 1440:
                EVIDENCE.mkdir(exist_ok=True)
                page.screenshot(path=str(EVIDENCE / "lesson01-desktop.png"), full_page=False, animations="disabled")
            if path == "/lessons/01.html" and width == 375:
                EVIDENCE.mkdir(exist_ok=True)
                page.screenshot(path=str(EVIDENCE / "lesson01-mobile.png"), full_page=False, animations="disabled")
            page.close()

    context = browser.new_context(viewport={"width": 1280, "height": 900})
    context.add_init_script("Object.defineProperty(HTMLAnchorElement.prototype, 'click', {configurable:true, value:function(){window.__openedHref=this.href;}});")
    page = context.new_page()
    page.goto(BASE + "/", wait_until="domcontentloaded")
    page.locator('#resume').click()
    homepage_starts_lesson = page.url.endswith('/lessons/01.html')
    page.goto(BASE + "/", wait_until="domcontentloaded")
    page.locator('[data-mode="teach"]').click()
    teach_mode = page.locator('body').evaluate("el => el.classList.contains('home-teacher')")
    page.locator('[data-mode="self"]').click()
    page.locator('[data-reader-size="large"]').click()
    reader = page.evaluate("({size:document.documentElement.dataset.reading, bodyFont:getComputedStyle(document.body).fontSize})")
    page.goto(BASE + "/lessons/01.html", wait_until="domcontentloaded")
    page.locator('#people').fill('3')
    page.locator('#soupForm button[type=submit]').click()
    soup_result = page.locator('#soupResult').inner_text()
    page.locator('[data-mark-complete]').click()
    completed = page.locator('[data-mark-complete]').get_attribute('aria-pressed')
    page.reload(wait_until="domcontentloaded")
    completion_persisted = '已完成本課' in page.locator('[data-mark-complete]').inner_text()
    page.locator('[data-mode="teach"]').click()
    teacher_mode = page.locator('body').evaluate("el => el.classList.contains('teacher-focus')")
    current_before = page.locator('#nowtext').inner_text()
    page.locator('[data-step-link][href="#steps"]').first.click()
    active_step = page.locator('[data-step-link][href="#steps"]').first.get_attribute('aria-current')
    results["interactions"]["homeTeacherModeWorks"] = teach_mode
    results["interactions"]["readerLargeMode"] = reader
    results["interactions"]["soupCalculatorResultForThree"] = soup_result
    results["interactions"]["completionPersistsAfterReload"] = completion_persisted and completed == "true"
    results["interactions"]["lessonTeacherModeWorks"] = teacher_mode
    results["interactions"]["stepNavigationMarksActive"] = active_step
    results["interactions"]["initialStepStatus"] = current_before
    results["scenarios"] = {"firstOpenStartsFirstLesson": homepage_starts_lesson}

    page.goto(BASE + "/lessons/02.html", wait_until="domcontentloaded")
    page.locator('#timerStart').click()
    page.wait_for_timeout(900)
    page.locator('#timerReset').click()
    page.wait_for_timeout(5100)
    canceled = page.locator('#timerOut').inner_text()
    page.locator('#timerStart').click()
    page.wait_for_timeout(5150)
    completed_timer = page.locator('#timerOut').inner_text()
    results["interactions"]["timerCancelSuppressesOldNoticeAfterFiveSeconds"] = canceled == "未開始。"
    results["interactions"]["timerCompletesAfterFiveSeconds"] = completed_timer.startswith("時間到")

    page.goto(BASE + "/share.html", wait_until="domcontentloaded")
    page.locator('#shareUrl').fill('http://localhost:8080/private')
    page.locator('#shareForm button[type=submit]').click()
    local_rejected = '公開 HTTPS' in page.locator('#shareMsg').inner_text()
    page.locator('#shareUrl').fill('https://sample-preview.workers.dev/lesson')
    page.locator('#shareForm button[type=submit]').click()
    preview_msg = page.locator('#shareMsg').inner_text()
    preview_rejected = '預覽' in preview_msg or '毋須登入' in preview_msg
    page.locator('#shareUrl').fill('https://example.com/course')
    page.locator('#shareForm button[type=submit]').click()
    shared_href = page.evaluate('window.__openedHref || ""')
    results["interactions"]["shareRejectsLocalHttp"] = local_rejected
    results["interactions"]["shareRejectsTemporaryPreview"] = preview_rejected
    results["interactions"]["shareOpensWhatsAppDraftForPublicHttps"] = shared_href.startswith("https://wa.me/") and "example.com" in shared_href

    video_page = context.new_page()
    video_page.goto(BASE + "/lessons/01.html", wait_until="domcontentloaded")
    video_page.wait_for_function("document.querySelector('#lesson-video').readyState >= 1", timeout=25000)
    metadata = video_page.evaluate("""() => {
      const v=document.querySelector('#lesson-video');
      return {duration:Math.round(v.duration), controls:v.controls, trackSource:v.querySelector('track').src,
        trackReady:v.textTracks.length>0, trackCues:v.textTracks[0]?.cues?.length||0,
        requestFullscreen:typeof v.requestFullscreen==='function'};
    }""")
    video_page.evaluate("document.querySelector('#lesson-video').muted=true")
    video_page.evaluate("document.querySelector('#lesson-video').play()")
    video_page.wait_for_function("!document.querySelector('#lesson-video').paused", timeout=5000)
    video_page.wait_for_timeout(800)
    media_played = video_page.evaluate("""() => { const v=document.querySelector('#lesson-video'); v.pause(); return v.currentTime>0; }""")
    video_page.evaluate("document.querySelector('#watch-extras').open=true")
    video_page.locator('.chapter-list > summary').click()
    video_page.locator('[data-seek="31.157"]').click()
    video_page.wait_for_function("Math.abs(document.querySelector('#lesson-video').currentTime - 31.157) < 1", timeout=5000)
    chapter_rewind = video_page.evaluate("""() => {
      const v=document.querySelector('#lesson-video');
      const inView=v.getBoundingClientRect().top < innerHeight && v.getBoundingClientRect().bottom > 0;
      v.pause();
      return inView && Math.abs(v.currentTime - 31.157) < 1;
    }""")
    video_page.wait_for_function("document.querySelector('#lesson-pace-speed') !== null", timeout=3000)
    video_page.locator('.lesson-pace-details > summary').click()
    video_page.select_option('#lesson-pace-speed', '0.95')
    speed = video_page.evaluate("document.querySelector('#lesson-video').playbackRate")
    fullscreen = False
    if metadata["requestFullscreen"]:
        video_page.evaluate("document.querySelector('#lesson-video').requestFullscreen()")
        video_page.wait_for_function("document.fullscreenElement === document.querySelector('#lesson-video')", timeout=3000)
        fullscreen = video_page.evaluate("document.fullscreenElement === document.querySelector('#lesson-video')")
        video_page.evaluate("document.exitFullscreen()")
    video_page.wait_for_function("document.querySelector('#lesson-video').textTracks[0]?.cues?.length > 0", timeout=10000)
    metadata["trackCues"] = video_page.evaluate("document.querySelector('#lesson-video').textTracks[0].cues.length")
    results["media"].update({"lesson01Metadata":metadata,"playPauseAdvancesVideo":media_played,"chapterSeekReturnsToVideo":chapter_rewind,"speedControlSets095":speed == 0.95,"videoFullscreenApiWorks":fullscreen})

    phone_page = browser.new_page(viewport={"width": 320, "height": 700})
    phone_page.goto(BASE + "/lessons/01.html", wait_until="domcontentloaded")
    phone_flow = phone_page.evaluate("""() => {
      const rect = selector => document.querySelector(selector).getBoundingClientRect();
      const prepare=rect('#prepare'), video=rect('#watch'), steps=rect('#steps');
      return {
        width:document.documentElement.scrollWidth,
        ordered:prepare.top < video.top && video.top < steps.top,
        videoFits:video.left >= 0 && video.right <= innerWidth,
        stepsFit:steps.left >= 0 && steps.right <= innerWidth,
      };
    }""")
    phone_page.locator('[data-step-link][href="#steps"]').first.click()
    phone_page.wait_for_function("""() => {
      const r=document.querySelector('#steps').getBoundingClientRect();
      return r.top < innerHeight && r.bottom > 0 && document.querySelector('[data-step-link][href="#steps"]').getAttribute('aria-current') === 'step';
    }""", timeout=5000)
    phone_step_visible = phone_page.evaluate("""() => {
      const r=document.querySelector('#steps').getBoundingClientRect();
      return r.top < innerHeight && r.bottom > 0 && document.querySelector('[data-step-link][href="#steps"]').getAttribute('aria-current') === 'step';
    }""")
    results["scenarios"]["smallPhoneStacksVideoAndPracticeWithoutOverlap"] = phone_flow
    results["scenarios"]["smallPhoneCanJumpToPracticeStep"] = phone_step_visible
    phone_page.close()

    narrow_chapter_layout = []
    for width in (320, 375):
        for path in ("/lessons/06.html", "/lessons/09.html"):
            chapter_page = browser.new_page(viewport={"width": width, "height": 800})
            chapter_page.route("**/media/*.mp4*", lambda route: route.abort())
            chapter_page.goto(BASE + path, wait_until="domcontentloaded")
            chapter_layout = chapter_page.evaluate("""() => {
              const extras=document.querySelector('#watch-extras'); if(extras) extras.open=true;
              const chapters=document.querySelector('.chapter-list'); if(chapters) chapters.open=true;
              return [...document.querySelectorAll('.chapter-list button')].map(button => {
                const r=button.getBoundingClientRect();
                return {left:Math.round(r.left), right:Math.round(r.right), viewport:innerWidth};
              });
            }""")
            fits = bool(chapter_layout) and all(item["left"] >= 0 and item["right"] <= width for item in chapter_layout)
            narrow_chapter_layout.append({"path": path, "width": width, "fits": fits, "buttons": chapter_layout})
            chapter_page.close()
    results["scenarios"]["narrowChapterButtonsFit"] = narrow_chapter_layout

    error_context = browser.new_context(viewport={"width": 1280, "height": 900})
    error_page = error_context.new_page()
    error_page.route("**/media/01.mp4*", lambda route: route.abort("internetdisconnected"))
    error_page.goto(BASE + "/lessons/01.html", wait_until="domcontentloaded")
    error_page.wait_for_function("!document.querySelector('[data-video-error]').hidden", timeout=7000)
    results["media"]["failedVideoShowsFriendlyNotice"] = error_page.locator('[data-video-error]').is_visible()
    error_page.locator("#watch-extras > summary").click()
    error_page.locator(".transcript > summary").click()
    results["media"]["failedVideoCanStillReadTranscript"] = error_page.locator('.transcript-body').inner_text().strip() != ""
    error_context.close()

    # Every acceptance value below must pass before the browser run is considered green.
    required = [
      results["interactions"]["homeTeacherModeWorks"],
      results["interactions"]["completionPersistsAfterReload"],
      results["interactions"]["timerCancelSuppressesOldNoticeAfterFiveSeconds"],
      results["interactions"]["timerCompletesAfterFiveSeconds"],
      results["interactions"]["shareRejectsLocalHttp"],
      results["interactions"]["shareRejectsTemporaryPreview"],
      results["interactions"]["shareOpensWhatsAppDraftForPublicHttps"],
      results["scenarios"]["firstOpenStartsFirstLesson"],
      results["scenarios"]["smallPhoneStacksVideoAndPracticeWithoutOverlap"]["width"] == 320,
      results["scenarios"]["smallPhoneStacksVideoAndPracticeWithoutOverlap"]["ordered"],
      results["scenarios"]["smallPhoneStacksVideoAndPracticeWithoutOverlap"]["videoFits"],
      results["scenarios"]["smallPhoneStacksVideoAndPracticeWithoutOverlap"]["stepsFit"],
      results["scenarios"]["smallPhoneCanJumpToPracticeStep"],
      all(item["fits"] for item in results["scenarios"]["narrowChapterButtonsFit"]),
      results["media"]["playPauseAdvancesVideo"],
      results["media"]["chapterSeekReturnsToVideo"],
      results["media"]["speedControlSets095"],
      results["media"]["videoFullscreenApiWorks"],
      results["media"]["failedVideoShowsFriendlyNotice"],
      results["media"]["failedVideoCanStillReadTranscript"],
    ]
    results["errors"].extend(["one or more interaction/media checks failed"] if not all(required) else [])
    browser.close()

EVIDENCE.mkdir(exist_ok=True)
(EVIDENCE / "browser-acceptance.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({"pages":len(PAGES),"viewportWidths":WIDTHS,"layoutCases":len(results['layout']),"errors":results['errors'],"interactions":results['interactions'],"scenarios":results['scenarios'],"media":results['media']},ensure_ascii=False,indent=2))
raise SystemExit(1 if results["errors"] else 0)
