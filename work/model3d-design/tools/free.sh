#!/bin/sh
# prints the free memory in MB, and fails when there is less than 500, so that no browser is opened then
m=$(powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r'); echo "free $m MB"; [ "$m" -ge 500 ]
