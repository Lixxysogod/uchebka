; День 10. Безопасный учебный пример для FASM.
; Программа только показывает окно сообщения и завершается.

include 'win32ax.inc'

.data
    Caption db 'Uchebnaya praktika',0
    Text    db 'Day 10: practice and learn!',0

.code
start:
    invoke MessageBox,0,Text,Caption,MB_OK
    invoke ExitProcess,0

.end start
