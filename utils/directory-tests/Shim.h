#pragma once
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <cstring>
using int32 = int32_t;
using uint32 = uint32_t;
class CGeneral {
public:
 static int faststricmp(const char *a, const char *b) { return _stricmp(a, b); }
};
class CFileMgr {
public:
 static int OpenFile(const char *, const char *) { std::abort(); }
 static int OpenFileForWriting(const char *) { std::abort(); }
 static size_t Read(int, const char *, size_t) { std::abort(); }
 static size_t Write(int, const char *, size_t) { std::abort(); }
 static int CloseFile(int) { std::abort(); }
};
