// Rewrites a U1 print file while it is being copied: adds the chosen options to the
// START_PRINT / PRINT_START line and sends tool T0 to another tool. Works on pieces of
// any size, so a line that arrives in two halves over a slow connection stays whole.
// No Arduino code in here, so it can be tested on a PC.
#pragma once
#include <string.h>
#include <stdio.h>
#include <stddef.h>

template <typename Put>        // Put: bool(const char *data, size_t n), false = could not write
class GcodePatcher {
public:
  GcodePatcher(Put put, const char *injection, int t0) : put_(put), inj_(injection), t0_(t0) {}

  bool feed(const char *p, size_t n) {
    while (n && ok_) {
      if (raw_) { ok_ = put_(p, n); return ok_; }           // nothing left to change
      const char *nl = (const char *)memchr(p, '\n', n);
      size_t part = nl ? (size_t)(nl - p) + 1 : n;
      if (!long_ && len_ + part > sizeof(line_)) {          // far too long to be a command
        ok_ = put_(line_, len_); len_ = 0; long_ = true;
      }
      if (long_) ok_ = ok_ && put_(p, part);
      else { memcpy(line_ + len_, p, part); len_ += part; }
      if (nl) endLine();
      p += part; n -= part;
    }
    return ok_;
  }
  bool finish() { if (len_ && ok_) endLine(); return ok_; } // last line without a newline
  bool foundStart() const { return found_; }

private:
  Put put_; const char *inj_; int t0_;
  char line_[1024]; size_t len_ = 0;
  int lines_ = 0;
  bool found_ = false, long_ = false, raw_ = false, ok_ = true;

  void endLine() {
    if (!long_) {
      size_t body = len_;
      if (body && line_[body - 1] == '\n') body--;
      if (body && line_[body - 1] == '\r') body--;
      size_t from = 0;
      if (t0_) {
        char to[8]; int tn = snprintf(to, sizeof(to), "T%d", t0_);
        for (size_t i = 0; i + 1 < body && ok_; i++) {
          if (line_[i] == 'T' && line_[i + 1] == '0' && (i + 2 == body || line_[i + 2] == ' ' || line_[i + 2] == ';')) {
            ok_ = put_(line_ + from, i - from) && put_(to, (size_t)tn);
            from = i + 2; i++;
          }
        }
      }
      ok_ = ok_ && put_(line_ + from, body - from);
      if (!found_ && body >= 11 && (!memcmp(line_, "START_PRINT", 11) || !memcmp(line_, "PRINT_START", 11))) {
        ok_ = ok_ && put_(inj_, strlen(inj_));
        found_ = true;
      }
      ok_ = ok_ && put_(line_ + body, len_ - body);         // the line ending, as it was
    }
    len_ = 0; long_ = false; lines_++;
    if (!t0_ && (found_ || lines_ >= 500)) raw_ = true;
  }
};
