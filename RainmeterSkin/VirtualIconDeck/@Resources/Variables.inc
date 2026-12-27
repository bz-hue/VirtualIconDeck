[Variables]
; --- Paths ---
; Automatically updated by setup.bat (defaults to Documents\VirtualIconDeck)
ProjectDir=#@#..\..\..\..\VirtualIconDeck

; --- Skin Dimensions ---
Columns=9
Rows=4
ButtonSize=116
GapX=30
GapY=30
PaddingX=20
PaddingY=21
DeckWidth=(#Columns# * #ButtonSize# + (#Columns#-1) * #GapX# + #PaddingX# * 2)
DeckHeight=(#Rows# * #ButtonSize# + (#Rows#-1) * #GapY# + #PaddingY# * 2)
SearchAreaHeight=100
BgWidth=#DeckWidth#
BgHeight=(#DeckHeight# + #SearchAreaHeight#)

; --- UI Colors ---
BgColor=0,0,0,180
FontName=Segoe UI
FontColor=255,255,255,255
FontColorDim=170,170,180,255

ButtonHoverColor=255,255,255,30
ButtonActiveColor=255,255,255,50
IconColor=170,170,180,255
IconActiveColor=255,255,255,255
StrokeColor=255,255,255,20

; --- Search ---
SearchQuery=
