<?php
// Split complete tags, keeping other attribute values and inline scripts opaque.
function u5StylesheetParts($text) {
    $parts=preg_split('~(<!--.*?-->|<(?:script|style)\b[^>]*>.*?</(?:script|style)\s*>|<link\b(?:[^"\'<>]++|"[^"]*+"|\'[^\']*+\')*+>)~is',$text,-1,PREG_SPLIT_DELIM_CAPTURE);
    if ($parts===false) throw new RuntimeException('Cannot parse stylesheet links.');
    return $parts;
}

function u5RepairStylesheetQueries($source) {
    $parts=u5StylesheetParts($source);
    foreach ($parts as $i=>$tag) {
        if ($i%2!==1 || stripos($tag,'<link')!==0) continue;
        // A previous migration inserted exactly two quotes separated by one space.
        $parts[$i]=preg_replace('~"[^"]*"(*SKIP)(*F)|\'[^\']*\'(*SKIP)(*F)|(\s+href\s*=\s*["\'][^"\'<>\s]*r/(?:cssbase|base)\.css)" "\?~i','$1?',$tag,1);
        if ($parts[$i]===null) throw new RuntimeException('Cannot repair the stylesheet href.');
    }
    return implode('',$parts);
}

function u5StylesheetExport($source,$stamp,$before,$after) {
    if (stripos($source,'<link')===false) return str_replace($before,$after,$source);
    $parts=u5StylesheetParts($source);
    foreach ($parts as $i=>$part) {
        if ($i%2!==1 || stripos($part,'<link')!==0) {
            $parts[$i]=str_replace($before,$after,$part);
            continue;
        }
        $parts[$i]=preg_replace_callback('~"[^"]*"(*SKIP)(*F)|\'[^\']*\'(*SKIP)(*F)|(\s+href\s*=\s*)(["\'])([^"\']*)\2~i',function($m) use($stamp) {
            $url=$m[3];
            if (preg_match('~^(?:[a-z][a-z0-9+.-]*:|//)~i',$url)) return $m[0];
            $parts=explode('#',$url,2);
            $fragment=isset($parts[1]) ? '#'.$parts[1] : '';
            $path=explode('?',$parts[0],2);
            if (!preg_match('~\.css$~iD',$path[0])) return $m[0];
            $query=$path[1] ?? '';
            // A bare timestamp is the legacy cache key. Leave authored parameters intact.
            if ($query==='' || preg_match('~^\d{10}$~D',$query)) $query=(string)$stamp;
            else $query=$stamp.'&amp;'.$query;
            return $m[1].$m[2].$path[0].'?'.$query.$fragment.$m[2];
        },$part,1);
        if ($parts[$i]===null) throw new RuntimeException('Cannot export the stylesheet href.');
    }
    return implode('',$parts);
}

/*
 * u5CMS NG: visitor pages are UTF-8, while the CMS keeps code objects in
 * Windows-1252. A stylesheet or script export that contains non-ASCII
 * characters is therefore written as UTF-8 with a byte order mark. Browsers
 * give the mark precedence over the page encoding, a charset attribute and
 * the HTTP header, so the same file is read correctly by UTF-8 visitor pages
 * and by the Windows-1252 pages of the classic backend. ASCII-only exports
 * and the HTML template (read by PHP) keep their bytes.
 */
function u5StylesheetBytes($name,$bytes) {
    $name=(string)$name;
    if ($name==='htmltemplate' || preg_match('/!(?:html|json)$/D',$name)) return $bytes;
    if (strncmp($bytes,"\xEF\xBB\xBF",3)===0 || !function_exists('mb_convert_encoding')) return $bytes;
    // A letter the CMS cannot keep as one byte is kept as a character number (&#8594;). A style rule has no use for
    // that form - content:"&#8594;" shows those seven signs - so a stylesheet gets the letter itself.
    $numbered=(strncmp($name,'css',3)===0 || substr($name,-4)==='!css') && preg_match('/&#(?:1[6-9][0-9]|[2-9][0-9]{2}|[1-9][0-9]{3,6});/',$bytes);
    if (!$numbered && !preg_match('/[\x80-\xFF]/',$bytes)) return $bytes;
    if (!mb_check_encoding($bytes,'UTF-8')) $bytes=mb_convert_encoding($bytes,'UTF-8','Windows-1252');
    if ($numbered) $bytes=preg_replace_callback('/&#([1-9][0-9]{2,6});/',function($m) {
        $code=(int)$m[1];
        return $code<160 || $code>0x10FFFF || ($code>=0xD800 && $code<=0xDFFF) ? $m[0] : mb_convert_encoding(pack('N',$code),'UTF-8','UTF-32BE');
    },$bytes);
    return "\xEF\xBB\xBF".$bytes;
}
