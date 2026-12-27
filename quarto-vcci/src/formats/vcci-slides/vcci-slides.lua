--[[ VCCI slides (reveal.js).
  # Title                      part opener: blue slide, "Phần 1 / 3"; the gold arc around the drum shows the part
  ## Title {label="..."}       small bronze label above the title (CSS reads data-label)
  ## Title {.closing}          closing slide: numbered messages on the left, ::: contact on the blue panel
  ::: figures                  key figures, one per line: "64 ngày | mô tả | so sánh"
  ::: chart-text               the first block (a chart) in the wide column, everything after it beside the chart
  ::: code-steps               a code block with code-line-numbers="1-2|3|4", then one chart for each step
  ::: {.contact qr="https://"} logo, QR code of the address, and the text of the block
  ::: {.highlight title=""}, ::: lead, ::: source
  Charts saved as SVG are written into the page, so their text uses the slide fonts on any computer. ]]
local part, parts, charts, english = 0, 0, 0, false

local function read(path)
  local f = io.open(path, 'rb'); if not f then return nil end
  local s = f:read('a'); f:close(); return s
end
local function esc(s) return (s:gsub('&', '&amp;'):gsub('<', '&lt;'):gsub('"', '&quot;')) end
local function html(s) return pandoc.RawBlock('html', s) end
local function has(d, class) return d.classes and d.classes:includes(class) end

-- one arc per part around the drum (centre 1500, 1010; 756.3 x 772, as upright as the drum; from 188 to 271 degrees); the current one is gold
local function arcs(k, n)
  local out, step, gap = {}, 83 / n, n > 1 and 1.4 or 0
  local function at(a) return string.format('%.1f %.1f', 1500 + 756.3 * math.cos(math.rad(a)), 1010 + 772 * math.sin(math.rad(a))) end
  for i = 0, n - 1 do
    local a = 188 + i * step
    table.insert(out, string.format('<path%s d="M%sA756.3 772 0 0 1 %s"/>', i == k - 1 and '' or ' class="other"', at(a), at(a + step - (i < n - 1 and gap or 0))))
  end
  return '<svg class="drum-arc" viewBox="0 0 1600 900" aria-hidden="true">' .. table.concat(out) .. '</svg>'
end

--[[ QR code (ISO/IEC 18004), byte mode, error correction M, versions 1 to 6: up to 106 bytes ]]
local QR = { { 16, 10, 1 }, { 28, 16, 1 }, { 44, 26, 1 }, { 32, 18, 2 }, { 43, 24, 2 }, { 27, 16, 4 } }   -- data and correction bytes per block, blocks
local function qr(text)
  local version
  for v, q in ipairs(QR) do if #text <= q[1] * q[3] - 2 then version = v; break end end
  if not version then return nil end
  local size, ecc, blocks = table.unpack(QR[version])
  local total = size * blocks
  -- data: mode, length, bytes, padding
  local bits = {}
  local function put(value, n) for i = n - 1, 0, -1 do bits[#bits + 1] = value >> i & 1 end end
  put(4, 4); put(#text, 8)
  for i = 1, #text do put(text:byte(i), 8) end
  put(0, math.min(4, total * 8 - #bits)); while #bits % 8 > 0 do bits[#bits + 1] = 0 end
  local data = {}
  for i = 1, #bits, 8 do local b = 0; for j = 0, 7 do b = b << 1 | bits[i + j] end; data[#data + 1] = b end
  local pad = { 0xEC, 0x11 }
  for i = 1, total - #data do data[#data + 1] = pad[(i - 1) % 2 + 1] end
  -- Reed-Solomon correction bytes over GF(256)
  local ex, lg, x = {}, {}, 1
  for i = 0, 254 do ex[i] = x; ex[i + 255] = x; lg[x] = i; x = x << 1; if x > 255 then x = x ~ 0x11D end end
  local function mul(a, b) return (a == 0 or b == 0) and 0 or ex[lg[a] + lg[b]] end
  local g = { 1 }
  for i = 0, ecc - 1 do
    local n = {}; for j = 1, #g + 1 do n[j] = (g[j] or 0) ~ mul(g[j - 1] or 0, ex[i]) end; g = n
  end
  local D, E = {}, {}
  for b = 1, blocks do
    local r = {}; D[b] = {}
    for i = 1, size do D[b][i] = data[(b - 1) * size + i]; r[i] = D[b][i] end
    for i = size + 1, size + ecc do r[i] = 0 end
    for i = 1, size do local c = r[i]; for j = 1, #g do r[i + j - 1] = r[i + j - 1] ~ mul(g[j], c) end end
    E[b] = table.move(r, size + 1, size + ecc, 1, {})
  end
  local stream = {}
  local function add(byte) for i = 7, 0, -1 do stream[#stream + 1] = byte >> i & 1 end end
  for i = 1, size do for b = 1, blocks do add(D[b][i]) end end
  for i = 1, ecc do for b = 1, blocks do add(E[b][i]) end end
  -- function patterns (rows and columns from 0)
  local N, M, fixed = 17 + 4 * version, {}, {}
  for r = 0, N - 1 do M[r] = {}; fixed[r] = {} end
  local function set(r, c, v) if r >= 0 and c >= 0 and r < N and c < N then M[r][c] = v and 1 or 0; fixed[r][c] = true end end
  for _, o in ipairs({ { 0, 0 }, { 0, N - 7 }, { N - 7, 0 } }) do
    for i = -1, 7 do for j = -1, 7 do
      set(o[1] + i, o[2] + j, i >= 0 and i <= 6 and j >= 0 and j <= 6 and (i == 0 or i == 6 or j == 0 or j == 6 or (i >= 2 and i <= 4 and j >= 2 and j <= 4)))
    end end
  end
  if version > 1 then
    local c = 4 * version + 10
    for i = -2, 2 do for j = -2, 2 do set(c + i, c + j, math.max(math.abs(i), math.abs(j)) ~= 1) end end
  end
  for i = 8, N - 9 do set(6, i, i % 2 == 0); set(i, 6, i % 2 == 0) end
  local f1, f2 = {}, {}
  for _, i in ipairs({ 0, 1, 2, 3, 4, 5, 7, 8 }) do f1[#f1 + 1] = { 8, i } end
  for _, i in ipairs({ 7, 5, 4, 3, 2, 1, 0 }) do f1[#f1 + 1] = { i, 8 } end
  for i = 0, 6 do f2[#f2 + 1] = { N - 1 - i, 8 } end
  for i = 0, 7 do f2[#f2 + 1] = { 8, N - 8 + i } end
  for i = 1, 15 do set(f1[i][1], f1[i][2], false); set(f2[i][1], f2[i][2], false) end
  set(N - 8, 8, true)
  -- data in two-module columns from the right, up and down
  local k, up, col = 1, true, N - 1
  while col > 0 do
    if col == 6 then col = col - 1 end
    for i = 0, N - 1 do
      local r = up and N - 1 - i or i
      for c = col, col - 1, -1 do if not fixed[r][c] then M[r][c] = stream[k] or 0; k = k + 1 end end
    end
    up = not up; col = col - 2
  end
  local masks = {
    function(i, j) return (i + j) % 2 == 0 end, function(i) return i % 2 == 0 end, function(_, j) return j % 3 == 0 end,
    function(i, j) return (i + j) % 3 == 0 end, function(i, j) return (i // 2 + j // 3) % 2 == 0 end,
    function(i, j) return i * j % 2 + i * j % 3 == 0 end, function(i, j) return (i * j % 2 + i * j % 3) % 2 == 0 end,
    function(i, j) return ((i + j) % 2 + i * j % 3) % 2 == 0 end }
  local best, lowest
  for m = 0, 7 do
    local Q = {}
    for r = 0, N - 1 do Q[r] = {}; for c = 0, N - 1 do Q[r][c] = M[r][c] ~ ((not fixed[r][c] and masks[m + 1](r, c)) and 1 or 0) end end
    local rem = m << 10                    -- format information: level M is 00
    for i = 14, 10, -1 do if rem >> i & 1 == 1 then rem = rem ~ (0x537 << (i - 10)) end end
    local format = (m << 10 | rem) ~ 0x5412
    for i = 1, 15 do
      local v = format >> (15 - i) & 1
      Q[f1[i][1]][f1[i][2]] = v; Q[f2[i][1]][f2[i][2]] = v
    end
    -- penalty: long runs, 2 x 2 blocks, finder-like rows, uneven dark share
    local p, dark = 0, 0
    for a = 0, 1 do for i = 0, N - 1 do
      local s = {}; for j = 0, N - 1 do s[#s + 1] = a == 0 and Q[i][j] or Q[j][i] end
      local line = table.concat(s)
      for _, d in ipairs({ '0', '1' }) do for run in line:gmatch(d .. '+') do if #run >= 5 then p = p + #run - 2 end end end
      for _, pattern in ipairs({ '10111010000', '00001011101' }) do
        local at = line:find(pattern, 1, true)
        while at do p = p + 40; at = line:find(pattern, at + 1, true) end
      end
    end end
    for i = 0, N - 1 do for j = 0, N - 1 do
      dark = dark + Q[i][j]
      if i < N - 1 and j < N - 1 and Q[i][j] == Q[i][j + 1] and Q[i][j] == Q[i + 1][j] and Q[i][j] == Q[i + 1][j + 1] then p = p + 3 end
    end end
    p = p + 10 * (math.abs(dark * 100 // (N * N) - 50) // 5)
    if not lowest or p < lowest then best, lowest = Q, p end
  end
  local path = {}
  for i = 0, N - 1 do for j = 0, N - 1 do if best[i][j] == 1 then path[#path + 1] = string.format('M%d %dh1v1h-1z', j + 4, i + 4) end end end
  return string.format('<svg class="qr" role="img" aria-label="%s" viewBox="0 0 %d %d" shape-rendering="crispEdges"><path fill="#fff" d="M0 0h%dv%dH0z"/><path fill="{{Deep Navy}}" d="%s"/></svg>',
    esc((english and 'QR code: ' or 'Mã QR: ') .. text), N + 8, N + 8, N + 8, N + 8, table.concat(path))
end

-- long titles are set smaller so that they stay within three or four lines
local function size(inlines)
  local n = utf8.len(pandoc.utils.stringify(inlines)) or 0
  return n > 80 and 'longer' or n > 42 and 'long' or nil
end
local function Meta(m)
  if m.title then m['title-size'] = size(m.title) end
  return m
end

local function Header(h)
  if h.level ~= 1 then return end
  part = part + 1
  h.classes:insert('vcci-part')
  if size(h.content) then h.classes:insert(size(h.content)) end
  h.attributes['background-color'] = '{{VCCI Blue}}'
  h.attributes['background-gradient'] = 'radial-gradient(circle at 94% 112%, #3358AE, {{VCCI Blue}} 46%, #1E3B80 83%)'
  h.attributes.hero, h.attributes.icon = nil, nil
  return { h, html(arcs(part, parts) .. string.format('<p class="part-number">%s %d / %d</p>', english and 'Part' or 'Phần', part, parts)) }
end

local function figures(d)
  local out, list = {}, d.content[1] and d.content[1].t == 'BulletList'
  d = d:walk({ SoftBreak = function() return pandoc.LineBreak() end })
  for line in (pandoc.write(pandoc.Pandoc(d.content), 'plain', { wrap_text = 'none' }) .. '\n'):gmatch('([^\n]*)\n') do
    local c = {}
    if list then line = line:gsub('^%s*%-%s+', '') end   -- written as a bullet list
    for v in (line .. '|'):gmatch('%s*(.-)%s*|') do table.insert(c, v) end
    if #c >= 2 then
      table.insert(out, string.format('<div class="figure-card"><div class="value">%s</div><div class="what">%s</div>%s</div>',
        esc(c[1]), esc(c[2]), c[3] and '<div class="ref">' .. esc(c[3]) .. '</div>' or ''))
    end
  end
  return html('<div class="figures">' .. table.concat(out) .. '</div>')
end

local function Div(d)
  if has(d, 'figures') then return figures(d) end
  if has(d, 'chart-text') and #d.content > 2 then
    d.content = { d.content[1], pandoc.Div({ table.unpack(d.content, 2) }) }
    return d
  end
  if has(d, 'code-steps') then   -- the code, then one chart per step in the same place (CSS shows the chart of the current step)
    local steps = {}
    for i = 2, #d.content do steps[#steps + 1] = pandoc.Div({ d.content[i] }, { class = 'step' }) end
    d.content = { d.content[1], pandoc.Div(steps, { class = 'steps' }) }
    return d
  end
  if has(d, 'highlight') and d.attributes.title then
    d.content:insert(1, pandoc.Para({ pandoc.Strong(d.attributes.title) }))
    d.attributes.title = nil
    return d
  end
  if has(d, 'contact') then
    local plate = pandoc.Blocks({ html('<div class="vcci-logo" role="img" aria-label="VCCI"></div>') })
    local url = d.attributes.qr
    if url then
      local code = qr(url)
      if code then plate:insert(html(code))
      else io.stderr:write('WARNING: vcci-slides: the address in qr="..." is longer than 106 characters; no QR code\n') end
      d.attributes.qr = nil
    end
    plate:extend(d.content)
    d.content = { pandoc.Div(plate, { class = 'plate' }) }
    return d
  end
end

local function Image(img)
  if not img.src:match('%.svg$') then return end
  local s = read(img.src)
  if not s then return end
  charts = charts + 1
  local id = 'v' .. charts .. '-'
  -- charts share ids (a clip in a hidden chart would hide parts of the next one) and matplotlib styles "*"
  s = s:gsub('^.-<svg', '<svg', 1):gsub('<metadata>.-</metadata>', '')
       :gsub("(%sid=['\"])", '%1' .. id):gsub('url%(#', 'url(#' .. id):gsub("(href=['\"]#)", '%1' .. id)
       :gsub('(<style[^>]*>)%*{', '%1.' .. id .. 'chart *{')
  -- the white ground of R and Stata charts: the slide's own ground shows instead
  s = s:gsub('<rect[^>]*>', function(r)
    if r:lower():match('fill:%s*#ffffff') or r:lower():match('fill:%s*none') then   -- Stata also draws a white frame
      return (r:gsub('fill:%s*#[Ff][Ff][Ff][Ff][Ff][Ff]', 'fill: none'):gsub('stroke:%s*#[Ff][Ff][Ff][Ff][Ff][Ff]', 'stroke: none'))
    end
  end)
  s = s:gsub('(<path[^>]*style="fill: )#ffffff"', '%1none"')   -- matplotlib: figure and axes grounds
  local alt = pandoc.utils.stringify(img.caption)
  if alt == '' then alt = img.attributes['fig-alt'] or img.attributes.alt or '' end
  local width = img.attributes.width
  s = s:gsub('^<svg', function()
    return string.format('<svg class="chart %schart" preserveAspectRatio="xMinYMin meet" role="img" aria-label="%s"%s', id, esc(alt),
      width and string.format(' style="width:%s"', esc(width)) or '')
  end)
  return pandoc.RawInline('html', s)
end

return {
  { Meta = function(m) english = m.lang ~= nil and pandoc.utils.stringify(m.lang):match('^en') ~= nil end },
  { Header = function(h) if h.level == 1 then parts = parts + 1 end end },
  { Meta = Meta, Header = Header, Div = Div, Image = Image } }
