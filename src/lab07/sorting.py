def bubble_sort(nums) -> list:
    result = list(nums)
    for end in range(len(result) - 1, 0, -1):
        swapped = False
        for i in range(end):
            if result[i] > result[i + 1]:
                result[i], result[i + 1] = result[i + 1], result[i]
                swapped = True
        if swapped == False:
            break
    return result


def insertion_sort(nums) -> list:
    result = list(nums)
    for i in range(len(result)):
        for j in range(i, 0, -1):
            if result[j] < result[j-1]:
                result[j], result[j-1] = result[j-1], result[j]
    return result


def selection_sort(nums) -> list:
    result = list(nums)
    for i in range(len(result)):
        smallest = i
        for j in range(i + 1, len(result)):
            if result[j] < result[smallest]:
                smallest = j
        if smallest != i:
            result[i], result[smallest] = result[smallest], result[i]
    return result
