param (
    [Parameter(Mandatory=$true)]
    [string]$lnkPath,
    [Parameter(Mandatory=$true)]
    [string]$outIconPath
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$targetToExtract = ""
$iconSource = $lnkPath # Use the shortcut/URL itself as the default source for icon extraction

if ($lnkPath.EndsWith(".lnk", [System.StringComparison]::OrdinalIgnoreCase)) {
    $WshShell = New-Object -ComObject WScript.Shell
    $shortcut = $WshShell.CreateShortcut($lnkPath)
    $targetToExtract = $shortcut.TargetPath
    if ([string]::IsNullOrWhiteSpace($targetToExtract)) {
        Write-Output $lnkPath
    } else {
        Write-Output $targetToExtract
    }
} elseif ($lnkPath.EndsWith(".url", [System.StringComparison]::OrdinalIgnoreCase)) {
    $content = Get-Content $lnkPath
    $urlLine = $content | Where-Object { $_ -match "^URL=" } | Select-Object -First 1
    if ($urlLine) {
        $targetToExtract = $urlLine.Substring(4).Trim()
    }
    
    # Steam URLs have an IconFile property!
    $iconFileLine = $content | Where-Object { $_ -match "^IconFile=" } | Select-Object -First 1
    if ($iconFileLine) {
        $iconSource = $iconFileLine.Substring(9).Trim()
    }
    
    Write-Output $targetToExtract
} else {
    $targetToExtract = $lnkPath
    $iconSource = $lnkPath
    Write-Output $targetToExtract
}

if (-Not [string]::IsNullOrWhiteSpace($iconSource)) {
    try {
        Add-Type -AssemblyName System.Drawing
        
        $csharpCode = @"
        using System;
        using System.Drawing;
        using System.Runtime.InteropServices;

        public class JumboIconExtractor {
            [DllImport("shell32.dll", CharSet = CharSet.Auto)]
            public static extern IntPtr SHGetFileInfo(string pszPath, uint dwFileAttributes, ref SHFILEINFO psfi, uint cbFileInfo, uint uFlags);

            [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Auto)]
            public struct SHFILEINFO {
                public IntPtr hIcon;
                public int iIcon;
                public uint dwAttributes;
                [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)]
                public string szDisplayName;
                [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 80)]
                public string szTypeName;
            }

            [DllImport("shell32.dll", EntryPoint = "#727")]
            public static extern int SHGetImageList(int iImageList, ref Guid riid, out IntPtr ppv);

            [DllImport("user32.dll", SetLastError = true)]
            public static extern bool DestroyIcon(IntPtr hIcon);

            public const uint SHGFI_SYSICONINDEX = 0x4000;
            public const int SHIL_JUMBO = 0x4;
            public const int SHIL_EXTRALARGE = 0x2;

            [ComImportAttribute()]
            [GuidAttribute("46EB5926-582E-4017-9FDF-E8998DAA0950")]
            [InterfaceTypeAttribute(ComInterfaceType.InterfaceIsIUnknown)]
            public interface IImageList {
                [PreserveSig] int Add(IntPtr hbmImage, IntPtr hbmMask, ref int pi);
                [PreserveSig] int ReplaceIcon(int i, IntPtr hicon, ref int pi);
                [PreserveSig] int SetOverlayImage(int iImage, int iOverlay);
                [PreserveSig] int Replace(int i, IntPtr hbmImage, IntPtr hbmMask);
                [PreserveSig] int AddMasked(IntPtr hbmImage, int crMask, ref int pi);
                [PreserveSig] int Draw(IntPtr pimldp);
                [PreserveSig] int Remove(int i);
                [PreserveSig] int GetIcon(int i, int flags, out IntPtr picon);
                [PreserveSig] int GetImageInfo(int i, IntPtr pImageInfo);
            }

            public static Icon Extract(string filePath) {
                SHFILEINFO shinfo = new SHFILEINFO();
                IntPtr ret = SHGetFileInfo(filePath, 0, ref shinfo, (uint)Marshal.SizeOf(shinfo), SHGFI_SYSICONINDEX);
                if (ret == IntPtr.Zero) return null;

                Guid iidImageList = new Guid("46EB5926-582E-4017-9FDF-E8998DAA0950");
                IntPtr ppv = IntPtr.Zero;
                
                int hres = SHGetImageList(SHIL_JUMBO, ref iidImageList, out ppv);
                if (hres != 0 || ppv == IntPtr.Zero) {
                    hres = SHGetImageList(SHIL_EXTRALARGE, ref iidImageList, out ppv);
                }

                if (hres == 0 && ppv != IntPtr.Zero) {
                    IImageList iml = (IImageList)Marshal.GetObjectForIUnknown(ppv);
                    IntPtr hIcon = IntPtr.Zero;
                    iml.GetIcon(shinfo.iIcon, 1, out hIcon);
                    if (hIcon != IntPtr.Zero) {
                        Icon icon = (Icon)Icon.FromHandle(hIcon).Clone();
                        DestroyIcon(hIcon);
                        Marshal.ReleaseComObject(iml);
                        return icon;
                    }
                    Marshal.ReleaseComObject(iml);
                }
                return null;
            }
        }
"@
        
        # We wrap Add-Type in try/catch just in case it's already added in the session (though rare in a short script run)
        try {
            Add-Type -TypeDefinition $csharpCode -ReferencedAssemblies System.Drawing -ErrorAction Stop
        } catch { }

        $icon = [JumboIconExtractor]::Extract($iconSource)
        if ($icon) {
            $bitmap = $icon.ToBitmap()
            $bitmap.Save($outIconPath, [System.Drawing.Imaging.ImageFormat]::Png)
            $bitmap.Dispose()
            $icon.Dispose()
        } else {
            # Fallback to standard ExtractAssociatedIcon if Jumbo fails
            $icon = [System.Drawing.Icon]::ExtractAssociatedIcon($iconSource)
            if ($icon) {
                $bitmap = $icon.ToBitmap()
                $bitmap.Save($outIconPath, [System.Drawing.Imaging.ImageFormat]::Png)
                $bitmap.Dispose()
                $icon.Dispose()
            }
        }
    } catch {
        Write-Error "Failed to extract icon: $_"
    }
}
