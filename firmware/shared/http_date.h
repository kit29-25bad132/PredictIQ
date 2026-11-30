#ifndef PREDICT_IQ_HTTP_DATE_H
#define PREDICT_IQ_HTTP_DATE_H

#include <stdint.h>
#include <string.h>
#include <time.h>

inline bool isLeapYearUtc(int year) {
    return year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
}

inline bool parseHttpDateUtc(const char* dateHeader, time_t* utcEpoch) {
    if (dateHeader == nullptr || utcEpoch == nullptr || strlen(dateHeader) != 29) {
        return false;
    }

    struct tm parsedDate = {};
    char* parseEnd = strptime(dateHeader, "%a, %d %b %Y %H:%M:%S GMT", &parsedDate);
    if (parseEnd == nullptr || *parseEnd != '\0') {
        return false;
    }

    const int year = parsedDate.tm_year + 1900;
    if (year < 1970 || parsedDate.tm_mon < 0 || parsedDate.tm_mon > 11 ||
        parsedDate.tm_hour < 0 || parsedDate.tm_hour > 23 ||
        parsedDate.tm_min < 0 || parsedDate.tm_min > 59 ||
        parsedDate.tm_sec < 0 || parsedDate.tm_sec > 59 ||
        parsedDate.tm_wday < 0 || parsedDate.tm_wday > 6) {
        return false;
    }

    static const int daysPerMonth[] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    int monthDays = daysPerMonth[parsedDate.tm_mon];
    if (parsedDate.tm_mon == 1 && isLeapYearUtc(year)) {
        ++monthDays;
    }
    if (parsedDate.tm_mday < 1 || parsedDate.tm_mday > monthDays) {
        return false;
    }

    int64_t daysSinceEpoch = 0;
    for (int currentYear = 1970; currentYear < year; ++currentYear) {
        daysSinceEpoch += isLeapYearUtc(currentYear) ? 366 : 365;
    }
    for (int month = 0; month < parsedDate.tm_mon; ++month) {
        daysSinceEpoch += daysPerMonth[month];
        if (month == 1 && isLeapYearUtc(year)) {
            ++daysSinceEpoch;
        }
    }
    daysSinceEpoch += parsedDate.tm_mday - 1;

    if ((daysSinceEpoch + 4) % 7 != parsedDate.tm_wday) {
        return false;
    }

    const int64_t secondsSinceEpoch =
        daysSinceEpoch * 86400LL +
        parsedDate.tm_hour * 3600LL +
        parsedDate.tm_min * 60LL +
        parsedDate.tm_sec;
    const time_t result = static_cast<time_t>(secondsSinceEpoch);
    if (secondsSinceEpoch <= 0 || static_cast<int64_t>(result) != secondsSinceEpoch) {
        return false;
    }

    *utcEpoch = result;
    return true;
}

#endif
