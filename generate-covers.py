#!/usr/bin/env python3
"""
gba_games_js Games Grid Generator
Creates an Xemu-style grid website from your gba_games_js games JSON
Shows title as text overlay when image fails to load
Uses cartridge code for image filenames
"""

import json
import os

# Configuration
JSON_FILE = "gbagames.json"
OUTPUT_HTML = "index.html"
PLACEHOLDER_IMAGE = "https://raw.githubusercontent.com/igiteam/gba-covers/refs/heads/master/gba-cover-default.png"
RAW_BASE_URL = "https://raw.githubusercontent.com/igiteam/gba-covers/refs/heads/main/covers"


def load_games_data():
    """Load games from JSON file and match with cover images"""
    if not os.path.exists(JSON_FILE):
        print(f"Error: {JSON_FILE} not found!")
        return None

    LABELS_FOLDER = "covers"
    if not os.path.exists(LABELS_FOLDER):
        print(f"Error: '{LABELS_FOLDER}' folder not found!")
        return None

    # Load JSON data
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        games = json.load(f)

    print(f"Loaded {len(games)} games from JSON")

    # Get all cover files
    cover_files = {}
    for f in os.listdir(LABELS_FOLDER):
        if f.endswith(".png"):
            # Store cover by filename for easy lookup
            cover_files[f] = os.path.join(LABELS_FOLDER, f)

    print(f"Found {len(cover_files)} cover images in {LABELS_FOLDER}/")

    # Default cover URL to filter out
    DEFAULT_COVER_URL = "https://raw.githubusercontent.com/igiteam/gba.js/main/gba_covers/gba_default_cover.png"

    # Match games with covers
    matched_games = []
    matched_count = 0
    no_cover_count = 0
    default_cover_count = 0

    for game in games:
        # Skip if no title
        if "title" not in game or not game["title"]:
            continue

        # Check if game has default cover URL
        if "cover_url" in game and game["cover_url"] == DEFAULT_COVER_URL:
            default_cover_count += 1
            print(f"⏭️ Skipping (default cover): {game['title']}")
            continue  # Skip this game entirely

        # Check if this game has a cover
        if "cover_filename" in game and game["cover_filename"] in cover_files:
            # Game already has cover_filename in JSON
            game["has_local_cover"] = True
            game["cover_file_exists"] = True
            matched_games.append(game)
            matched_count += 1
            print(f"✓ Has cover: {game['title']} -> {game['cover_filename']}")
        else:
            # Try to find cover by other means
            cover_found = False

            # Try to find cover by binary_id
            if "binary_id" in game and game["binary_id"]:
                # Look for cover containing the binary_id
                for cover_file in cover_files.keys():
                    if game["binary_id"].lower() in cover_file.lower():
                        game["cover_filename"] = cover_file
                        game["has_local_cover"] = True
                        game["cover_file_exists"] = True
                        matched_games.append(game)
                        matched_count += 1
                        cover_found = True
                        print(f"✓ Matched by binary_id: {game['title']} -> {cover_file}")
                        break

            # Try to find cover by title
            if not cover_found and "title" in game:
                # Clean title for matching
                title_clean = game["title"].replace(" - ", " ").replace(":", "").replace("-", " ")
                title_parts = title_clean.lower().split()

                for cover_file in cover_files.keys():
                    cover_lower = cover_file.lower()
                    # Check if all significant title words appear in cover filename
                    matches = 0
                    for part in title_parts:
                        if len(part) > 3 and part in cover_lower:  # Only check words longer than 3 chars
                            matches += 1

                    if matches >= len(title_parts) * 0.5:  # At least 50% of words match
                        game["cover_filename"] = cover_file
                        game["has_local_cover"] = True
                        game["cover_file_exists"] = True
                        matched_games.append(game)
                        matched_count += 1
                        cover_found = True
                        print(f"✓ Matched by title: {game['title']} -> {cover_file}")
                        break

            if not cover_found:
                # No cover found for this game
                no_cover_count += 1
                print(f"✗ No cover match: {game['title']}")

    print(f"\n📊 Cover Matching Results:")
    print(f"   - Total games in JSON: {len(games)}")
    print(f"   - Games with default cover (skipped): {default_cover_count}")
    print(f"   - Games with matching covers: {matched_count}")
    print(f"   - Games without covers (skipped): {no_cover_count}")
    print(f"   - Total games included: {matched_count}")

    if matched_count == 0:
        print("\n❌ No matches found!")
        print("   Please check your covers folder and JSON data.")
        print("   Expected cover filenames like: '007 - Everything or Nothing (USA, Europe) (En,Fr,De).png'")

    return matched_games


def get_cartridge_image_url(game):
    """Get local cover image path"""
    if game.get("cover_file_exists", False) and "cover_filename" in game:
        # Use local cover file
        return f"{RAW_BASE_URL}/{game['cover_filename']}"

    # Fallback to remote placeholder
    return PLACEHOLDER_IMAGE


def generate_html(games):
    """Generate the grid website HTML"""

    games.sort(key=lambda x: str(x.get("title") or x.get("title_name_in_binaries") or "").lower())

    total_games = len(games)
    with_covers = 0
    safe_placeholder = PLACEHOLDER_IMAGE.replace('"', "&quot;")

    html = f"""<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <meta name="theme-color" content="#1a1a1a">
  <meta name="description" content="Browse and search {total_games} GBA game covers with instant filtering, zoom, and saved scroll position.">
  <title>GBA Games Collection - {total_games} Games</title>

  <link rel="icon" href="https://raw.githubusercontent.com/igiteam/gba-covers/refs/heads/main/gba-icon.png" type="image/png">
  <link rel="apple-touch-icon" href="https://raw.githubusercontent.com/igiteam/gba-covers/refs/heads/main/gba-icon.png" sizes="180x180">
  <link rel="icon" type="image/png" href="https://raw.githubusercontent.com/igiteam/gba-covers/refs/heads/main/gba-icon.png" sizes="192x192">
  <link rel="icon" type="image/png" href="https://raw.githubusercontent.com/igiteam/gba-covers/refs/heads/main/gba-icon.png" sizes="512x512">
  <meta itemprop="name" content="GBA Games Collection">
  <meta property="og:title" content="GBA Games Collection - {total_games} Games">
  <meta property="og:description" content="Browse and search {total_games} GBA game covers with instant filtering, zoom, and saved scroll position.">
  <meta property="og:image" content="https://raw.githubusercontent.com/igiteam/gba-covers/refs/heads/main/gba-icon.png">
  <meta property="og:url" content="">
  <meta property="og:type" content="website">
  <meta name="twitter:title" content="GBA Games Collection - {total_games} Games">
  <meta name="twitter:card" content="summary_large_image">

  <style>
    :root {{
      --zoom: 1;
      color-scheme: dark;
    }}

    *, *::before, *::after {{
      box-sizing: border-box;
    }}

    html {{
      scrollbar-width: thin;
      scrollbar-color: #1a1a1a #000000;
    }}

    html, body {{
      width: 100%;
      min-height: 100vh;
      min-height: 100dvh;
      background-color: #1a1a1a;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
      margin: 0;
      padding: 0 0 calc(64px + env(safe-area-inset-bottom, 0px)) 0;
      overflow-x: hidden;
    }}

    ::-webkit-scrollbar {{
      width: 10px;
      height: 10px;
    }}

    ::-webkit-scrollbar-track {{
      background: #000000;
    }}

    ::-webkit-scrollbar-thumb {{
      background: #1a1a1a;
      border-radius: 6px;
      border: 1px solid #000000;
    }}

    ::-webkit-scrollbar-thumb:hover {{
      background: #2b2b2b;
    }}

    /* Separate top bar with 4px top/bottom and 10px left/right margins */
    #saved-search-container {{
      position: sticky;
      top: 4px;
      z-index: 1000;
      background-color: #1a1a1a;
      margin: 4px 10px;
      padding: 0;
      width: auto;
    }}

    #saved-search-input {{
      padding: 10px;
      width: 100%;
      min-width: 0;
      border: 1px solid #555;
      border-radius: 4px;
      background: #444;
      color: white;
      flex: 1;
      font-size: 16px;
    }}

    .search-row {{
      display: flex;
      align-items: center;
      gap: 10px;
      min-width: 0;
    }}

    .icon {{
      width: 34px;
      height: 34px;
      border-radius: 4px;
      object-fit: cover;
      flex-shrink: 0;
    }}

    #saved-search-input::placeholder {{
      color: #aaa;
    }}

    #saved-results-count {{
      color: white;
      font-size: 14px;
      text-align: center;
      margin-top: 5px;
    }}

    /* Separate grid container below top bar */
    #results {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(calc(200px * var(--zoom)), 1fr));
      gap: calc(10px * var(--zoom));
      max-width: 1400px;
      margin: 4px auto 0;
      padding: 0 14px;
      background-color: #1a1a1a;
      position: relative;
      z-index: 1;
    }}

    .title-card-link {{
      display: block;
      text-decoration: none;
      color: inherit;
      min-width: 0;
    }}

    .title-card {{
      background: #2a2a2a;
      border-radius: 8px;
      overflow: hidden;
      transition: transform 0.2s;
    }}

    .title-card:hover {{
      transform: scale(1.04);
      z-index: 10;
    }}

    .title-card-container {{
      width: 100%;
      position: relative;
    }}

    .title-card-image-container {{
      width: 100%;
      aspect-ratio: 1/1;
      overflow: hidden;
      position: relative;
      background-color: #1a1a1a;
    }}

    .title-card-image-container img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
      transition: opacity 0.25s;
    }}

    .title-card-image-container img.error {{
      opacity: 0.25;
    }}

    .title-card-image-container .fallback-title {{
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 10px;
      box-sizing: border-box;
      background: linear-gradient(135deg, #2a2a2a 0%, #1a1a1a 100%);
      color: #ddd;
      font-size: clamp(11px, calc(13px * var(--zoom)), 17px);
      font-weight: 500;
      word-break: break-word;
      border: 1px solid #333;
    }}

    .fill-color-Playable {{
      background-color: #42991b !important;
      color: white !important;
      font-weight: 700 !important;
    }}

    .card-body {{
      flex: 1 1 auto;
      min-height: 1px;
      padding: calc(0.45rem * var(--zoom)) calc(0.75rem * var(--zoom)) !important;
    }}

    .text-center {{
      text-align: center !important;
    }}

    .py-1 {{
      padding-top: 0.25rem !important;
      padding-bottom: 0.25rem !important;
    }}

    .my-0 {{
      margin-top: 0 !important;
      margin-bottom: 0 !important;
    }}

    small {{
      font-size: clamp(10px, calc(12px * var(--zoom)), 15px);
    }}

    a {{
      text-decoration: none;
      color: inherit;
    }}

    /* Hide cards when searching */
    .title-card-link.hidden-game {{
      display: none !important;
    }}

    /* Fixed Bottom Bar: Zoom on left, Go to Top on right (no extra searchbar) */
    .bottom-bar {{
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      width: 100%;
      min-height: calc(46px + env(safe-area-inset-bottom, 0px));
      padding: 6px 14px calc(6px + env(safe-area-inset-bottom, 0px)) 14px;
      z-index: 10001;
      background: rgba(20, 20, 20, 0.95);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border-top: 1px solid rgba(255, 255, 255, 0.14);
      box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.6);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }}

    .bottom-zoom {{
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
    }}

    .zoom-icon {{
      color: #bbb;
      font-size: 12px;
      user-select: none;
      flex-shrink: 0;
    }}

    #zoom-slider {{
      width: 120px;
      min-width: 0;
      height: 4px;
      cursor: pointer;
      accent-color: #42991b;
    }}

    #zoom-value {{
      color: #e6e6e6;
      font-size: 12px;
      font-weight: 600;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      min-width: 40px;
      flex-shrink: 0;
    }}

    #scroll-top {{
      background: #42991b;
      color: #ffffff;
      border: none;
      border-radius: 6px;
      height: 30px;
      padding: 0 12px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      flex-shrink: 0;
      transition: background-color 0.2s, transform 0.15s;
    }}

    #scroll-top:hover {{
      background: #357a15;
      transform: translateY(-1px);
    }}

    #scroll-top:active {{
      transform: scale(0.96);
    }}

    @media (max-width: 560px) {{
      #results {{
        padding: 0 8px;
      }}
      #zoom-slider {{
        width: 84px;
      }}
      #zoom-value {{
        font-size: 11px;
        min-width: 34px;
      }}
      #scroll-top {{
        padding: 0 10px;
        font-size: 12px;
      }}
    }}
  </style>
</head>

<body>
  <div id="saved-search-container">
    <div class="search-row">
      <img src="https://raw.githubusercontent.com/igiteam/gba-covers/refs/heads/main/gba-icon.png" class="icon" alt="gba logo">
      <input type="text" id="saved-search-input" placeholder="Search {total_games} games... (Press '/' to focus)" autocomplete="off">
      <a href="https://www.aliexpress.com/item/1005007539923790.html" target="_blank" rel="noopener noreferrer">
        <img src="https://raw.githubusercontent.com/igiteam/gba-covers/refs/heads/main/gba-icon-2.png" class="icon" alt="gba Controller">
      </a>
      <a href="https://igiteam.github.io/gbamagazines" target="_blank" rel="noopener noreferrer">
        <img src="https://raw.githubusercontent.com/igiteam/gba-covers/refs/heads/main/gba-magazine.png" class="icon" alt="gba Magazine">
      </a>
    </div>
    <div id="saved-results-count"></div>
  </div>

  <div class="row" id="results">
"""

    for game in games:
        raw_title = str(game.get("title") or game.get("title_name_in_binaries") or "")
        title = raw_title.replace('"', "&quot;")

        cover_url = get_cartridge_image_url(game).replace('"', "&quot;")
        has_real_cover = bool(game.get("cover_file_exists", False) and game.get("cover_filename"))

        if has_real_cover or game.get("cartridge_code"):
            with_covers += 1

        title_display = "flex" if not has_real_cover else "none"
        cartridge_code = str(game.get("cartridge_code", "")).replace('"', "&quot;")

        html += f"""
    <div class="col px-1 mb-4 title-card" data-title-name="{title}" data-cartridge="{cartridge_code}">
      <a target="_blank" rel="noopener noreferrer" href="https://github.com/igiteam/gba-covers">
        <div class="mx-auto title-card-container">
          <div class="title-card-image-container">
            <img
              src="{cover_url}"
              loading="lazy"
              decoding="async"
              title="{title}"
              data-cartridge="{cartridge_code}"
              data-fallback-src="{safe_placeholder}"
              onload="if (this.nextElementSibling && this.src !== this.dataset.fallbackSrc) this.nextElementSibling.style.display='none';"
              onerror="
                if (!this.dataset.fallbackApplied) {{
                  this.dataset.fallbackApplied = '1';
                  this.classList.add('error');
                  if (this.dataset.fallbackSrc && this.src !== this.dataset.fallbackSrc) {{
                    this.src = this.dataset.fallbackSrc;
                  }}
                  const fb = this.parentNode.querySelector('.fallback-title');
                  if (fb) fb.style.display = 'flex';
                }} else {{
                  this.classList.add('error');
                  const fb = this.parentNode.querySelector('.fallback-title');
                  if (fb) fb.style.display = 'flex';
                }}
              ">
            <div class="fallback-title" style="display: {title_display};">{title}</div>
          </div>
          <div class="fill-color-Playable card-body text-center py-1 my-0"><small><strong>Play</strong></small></div>
        </div>
      </a>
    </div>"""

    html += f"""
  </div>

  <div class="bottom-bar">
    <div class="bottom-zoom">
      <span class="zoom-icon" title="Smaller covers">▫</span>
      <input type="range" id="zoom-slider" min="50" max="160" value="100" step="5" title="Card Zoom">
      <span class="zoom-icon" title="Larger covers">◻</span>
      <span id="zoom-value">100%</span>
    </div>
    <button id="scroll-top" type="button" title="Go to top">↑ Top</button>
  </div>

  <script>
    const searchInput = document.getElementById('saved-search-input');
    const resultsCount = document.getElementById('saved-results-count');
    const zoomSlider = document.getElementById('zoom-slider');
    const zoomValueEl = document.getElementById('zoom-value');
    const scrollTopBtn = document.getElementById('scroll-top');

    const ZOOM_STORAGE_KEY = 'gbagames-grid-zoom';
    const SCROLL_STORAGE_KEY = 'gbagames-scroll-y';

    let currentZoom = 100;
    let isRestoringScroll = false;
    let scrollSaveTimer = null;

    function loadSavedZoom() {{
      try {{
        const saved = localStorage.getItem(ZOOM_STORAGE_KEY);
        if (saved && !isNaN(saved)) {{
          currentZoom = Math.min(160, Math.max(50, parseInt(saved, 10)));
        }}
      }} catch (err) {{}}
      zoomSlider.value = currentZoom;
      zoomValueEl.textContent = currentZoom + '%';
      document.documentElement.style.setProperty('--zoom', currentZoom / 100);
    }}

    function applyZoom(newZoom) {{
      currentZoom = Math.min(160, Math.max(50, parseInt(newZoom, 10) || 100));
      document.documentElement.style.setProperty('--zoom', currentZoom / 100);
      zoomSlider.value = currentZoom;
      zoomValueEl.textContent = currentZoom + '%';
      try {{
        localStorage.setItem(ZOOM_STORAGE_KEY, String(currentZoom));
      }} catch (err) {{}}
    }}

    function saveScrollPosition() {{
      if (isRestoringScroll) return;
      const activeSearch = String(searchInput?.value || '').trim();
      if (activeSearch) return;
      try {{
        const y = Math.max(0, Math.round(window.scrollY || window.pageYOffset || 0));
        localStorage.setItem(SCROLL_STORAGE_KEY, String(y));
      }} catch (err) {{}}
    }}

    function clearSavedScrollPosition() {{
      try {{
        localStorage.removeItem(SCROLL_STORAGE_KEY);
      }} catch (err) {{}}
    }}

    function restoreSavedScrollPosition() {{
      const params = new URLSearchParams(window.location.search);
      if (params.get('search') && params.get('search').trim() !== '') return;
      let savedY = 0;
      try {{
        const raw = localStorage.getItem(SCROLL_STORAGE_KEY);
        if (raw && !isNaN(raw)) {{
          savedY = Math.max(0, parseInt(raw, 10));
        }}
      }} catch (err) {{}}
      if (savedY <= 20) return;

      isRestoringScroll = true;
      requestAnimationFrame(() => {{
        window.scrollTo(0, savedY);
        requestAnimationFrame(() => {{
          window.scrollTo(0, savedY);
          isRestoringScroll = false;
        }});
      }});
    }}

    // Convert title cards to links for search functionality using data-title-name (game["title"])
    function wrapCardsWithLinks() {{
      document.querySelectorAll('.title-card').forEach(card => {{
        if (card.parentElement?.classList.contains('title-card-link')) return;

        const title = card.getAttribute('data-title-name');

        const existingInnerLink = card.querySelector('a');
        if (existingInnerLink) {{
          while (existingInnerLink.firstChild) {{
            card.insertBefore(existingInnerLink.firstChild, existingInnerLink);
          }}
          existingInnerLink.remove();
        }}

        let url_path = '';
        if (title) {{
          url_path = title
            .toLowerCase()
            .replace(/[^\\w\\s-]/g, '')
            .replace(/\\s+/g, '-')
            .replace(/-+/g, '-')
            .replace(/^-|-$/g, '');
        }}

        if (url_path) {{
          const link = document.createElement('a');
          link.href = 'https://meyt.macosxjs.com/search/' + url_path + ' gba';
          link.className = 'title-card-link';
          link.rel = 'noopener noreferrer';
          link.target = '_blank';

          if (title) link.setAttribute('data-title-name', title);

          card.parentNode.insertBefore(link, card);
          link.appendChild(card);
        }}
      }});
    }}

    // Keep ?search= synced with the input bar in real time
    function syncSearchParamToUrl(rawValue) {{
      try {{
        const url = new URL(window.location.href);
        const trimmed = rawValue.trim();
        if (trimmed) {{
          url.searchParams.set('search', trimmed);
        }} else {{
          url.searchParams.delete('search');
        }}
        window.history.replaceState(null, '', url.toString());
      }} catch (err) {{
        // Ignore history restrictions if opened in restricted context
      }}
    }}

    // Apply search filter (matches both spaces and underscores in titles)
    function applySearchFilter(rawValue, updateUrl = true) {{
      const searchTerm = rawValue.toLowerCase().trim();
      const searchTermUnderscore = searchTerm.replace(/\\s+/g, '_');
      const links = document.querySelectorAll('.title-card-link');
      let count = 0;

      if (updateUrl) {{
        syncSearchParamToUrl(rawValue);
      }}

      links.forEach(link => {{
        const title = (link.getAttribute('data-title-name') || '').toLowerCase();
        const matches = !!searchTerm && (
          title.includes(searchTerm) ||
          (searchTermUnderscore && title.includes(searchTermUnderscore))
        );

        if (!searchTerm) {{
          link.classList.remove('hidden-game');
        }} else if (matches) {{
          link.classList.remove('hidden-game');
          count++;
        }} else {{
          link.classList.add('hidden-game');
        }}
      }});

      resultsCount.textContent =
        searchTerm ? `Found ${{count}} game${{count !== 1 ? 's' : ''}}` : '';

      if (!searchTerm) {{
        restoreSavedScrollPosition();
      }}
    }}

    function applySearchFromUrl() {{
      const params = new URLSearchParams(window.location.search);
      const initialSearch = params.get('search');
      if (initialSearch && initialSearch.trim() !== '') {{
        searchInput.value = initialSearch;
        applySearchFilter(initialSearch, false);
        return true;
      }}
      return false;
    }}

    wrapCardsWithLinks();
    loadSavedZoom();
    if (!applySearchFromUrl()) {{
      restoreSavedScrollPosition();
    }}

    if (zoomSlider) {{
      zoomSlider.addEventListener('input', (e) => {{
        applyZoom(e.target.value);
      }});
    }}

    if (scrollTopBtn) {{
      scrollTopBtn.addEventListener('click', () => {{
        clearSavedScrollPosition();
        window.scrollTo({{ top: 0, behavior: 'smooth' }});
      }});
    }}

    window.addEventListener('scroll', () => {{
      if (isRestoringScroll) return;
      clearTimeout(scrollSaveTimer);
      scrollSaveTimer = setTimeout(saveScrollPosition, 120);
    }}, {{ passive: true }});

    window.addEventListener('pagehide', saveScrollPosition);

    // Real-time search + URL sync
    searchInput.addEventListener('input', function (e) {{
      applySearchFilter(e.target.value, true);
    }});

    // Keyboard shortcuts: '/' focuses search, 'Escape' clears search and URL param
    document.addEventListener('keydown', function(e) {{
      if (e.key === '/' && document.activeElement !== searchInput) {{
        e.preventDefault();
        searchInput.focus();
      }}
      if (e.key === 'Escape' && document.activeElement === searchInput) {{
        searchInput.value = '';
        applySearchFilter('', true);
        searchInput.blur();
      }}
    }});
  </script>
</body>

</html>
"""

    return html, with_covers


def main():
    print("GBA Games Grid Generator")
    print("=" * 50)

    games = load_games_data()
    if not games:
        return

    print("Generating grid website with cartridge code images...")
    html_content, with_covers = generate_html(games)

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Website generated: {OUTPUT_HTML}")
    print(f"\nStatistics:")
    print(f"   - Total games: {len(games)}")
    print(f"   - Games with cartridge codes: {with_covers}")
    print(f"\nImage URL format: {RAW_BASE_URL}/[cartridge_code].png")


if __name__ == "__main__":
    main()
