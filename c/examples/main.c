#include <stdio.h>
#include "Test.h"

int main(int argc, char *argv[])
{
	if (argc < 2 || argv[1][0] == '4') {
		return TestCode_2in13_V4();
	}

	if (argv[1][0] == '3') {
		return TestCode_2in13_V3();
	}

	if (argv[1][0] == '2') {
		return TestCode_2in13();
	}

	if (argv[1][0] == '9') {
		return TestCode_2in9();
	}

	printf("Usage: %s [2|3|4|9]\n", argv[0]);
	return 1;
}
