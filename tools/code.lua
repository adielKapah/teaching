-- turn paragraphs styled "Code" into real code blocks; drop other custom-style wrappers
local function text_of(blocks)
  local out = {}
  for _, b in ipairs(blocks) do
    local parts = {}
    pandoc.walk_block(b, {
      Str = function(s) table.insert(parts, s.text) end,
      Space = function() table.insert(parts, " ") end,
      SoftBreak = function() table.insert(parts, "\n") end,
      LineBreak = function() table.insert(parts, "\n") end,
      Code = function(c) table.insert(parts, c.text) end,
    })
    table.insert(out, table.concat(parts))
  end
  return (table.concat(out, "\n"):gsub("\u{a0}", " "))
end
function Div(el)
  local cs = el.attributes["custom-style"]
  if cs == "Code" then
    return pandoc.CodeBlock(text_of(el.content), {class="csharp"})
  elseif cs then
    return el.content
  end
end
function Span(el)
  if el.attributes["custom-style"] then return el.content end
  if el.attributes["dir"] then return el.content end
end
