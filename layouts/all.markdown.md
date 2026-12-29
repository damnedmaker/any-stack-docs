{{- /* The source of the page. Relative .md links become the Markdown addresses of
       their pages. */ -}}
{{- $out := .RawContent -}}
{{- range findRESubmatch `\]\(([^)\s]+)\)` .RawContent -}}
  {{- $dest := index . 1 -}}
  {{- $u := urls.Parse $dest -}}
  {{- if and (not $u.IsAbs) $u.Path -}}
    {{- $target := "" -}}
    {{- if strings.HasSuffix $u.Path ".md" -}}
      {{- $target = site.GetPage (printf "/%s" (path.Join $.File.Dir $u.Path)) -}}
    {{- end -}}
    {{- with $target -}}
      {{- $href := (.OutputFormats.Get "markdown").Permalink -}}
      {{- with $u.Fragment }}{{ $href = printf "%s#%s" $href . }}{{ end -}}
      {{- $out = replace $out (printf "](%s)" $dest) (printf "](%s)" $href) -}}
    {{- else -}}
      {{- errorf "%s: broken link: %s" $.File.Path $dest -}}
    {{- end -}}
  {{- end -}}
{{- end -}}
{{- $out -}}
