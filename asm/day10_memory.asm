; День 10. Задание 3: просмотр содержимого памяти.
; Программа выводит первые восемь байт массива A в шестнадцатеричном виде.

include 'win32ax.inc'

.data
    Caption db 'Memory viewer',0
    formx   db '%08lx %08lx',0
    result  db 64 dup(0)
    A       db 0FFh,1h,'/','R','5','*',56,78,'0',1,2,3,4,6,7,8,9,0

.code
start:
    invoke wsprintf,result,formx,dword[A],dword[A+4]
    invoke MessageBox,0,result,Caption,MB_OK
    invoke ExitProcess,0

.end start
