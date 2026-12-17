; День 10. Задание 4.2: передача данных в MessageBox.
; Безопасный вариант: программа только выводит учебный текст.

format PE GUI 4.0
entry start

include 'win32ax.inc'

section '.data' data readable writeable
    Caption db 'Uchebnaya praktika',0
    Text db 'Study, practice, and improve!',13,
         'This message was prepared in Flat Assembler.',0

section '.code' code readable executable
start:
    invoke MessageBox,0,Text,Caption,MB_OK
    invoke ExitProcess,0

section '.idata' import data readable writeable
    library KERNEL32,'KERNEL32.DLL',\
            USER32,'USER32.DLL'
    import KERNEL32,\
           ExitProcess,'ExitProcess'
    import USER32,\
           MessageBox,'MessageBoxA'
