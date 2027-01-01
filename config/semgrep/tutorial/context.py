def display(first, second):
    print()
    print(first)
    print(first, second)
    print("ready")
    logger.info(first)
    logger.debug(second)


def preview(first):
    print(first)
    logger.info(first)
