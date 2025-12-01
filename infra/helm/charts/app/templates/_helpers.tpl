{{- define "mcp-server.name" -}}
{{- default .Chart.name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "mcp-server.fullname" -}}
{{- printf "%s-%s" (include "mcp-server.name" .) .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
