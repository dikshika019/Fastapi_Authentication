from bs4 import BeautifulSoup
import requests
import csv
import json

host = 'https://www.udemy.com'

courses_api_endpoint = '/api-2.0/discovery-units/all_courses/?p=1&page_size=16&category_id=%d&source_page=category_page&locale=en_US&currency=eur&navigation_locale=en_US&skip_price=true&sos=pc&fl=cat'

prices_api_endpoint = '/api-2.0/pricing/?course_ids=%s&fields[pricing_result]=price'

headers = {
    'User-Agent': 'Mozilla/5.0'
}

response = requests.get(host, headers=headers)

front_page_soup = BeautifulSoup(response.text, 'lxml')

top_categories = front_page_soup.select(
    'a[data-purpose="category-card-title-link"]'
)

with open('udemy.csv', 'w', newline='', encoding='utf-8') as file:

    writer = csv.writer(file)

    writer.writerow([
        'No.',
        'Category',
        'URL',
        'Name',
        'Description',
        'Author',
        'Rating',
        'Price',
    ])

    index = 0

    for top_category in top_categories:

        try:

            category_name = top_category.text.strip()

            category_url = host + top_category['href']

            response = requests.get(category_url, headers=headers)

            category_soup = BeautifulSoup(response.text, 'lxml')

            component = category_soup.find(
                'div',
                class_='ud-component--category--category'
            )

            if not component:
                continue

            page_object = json.loads(
                component['data-component-props']
            )

            category_id = page_object['pageObject']['id']

            response = requests.get(
                host + courses_api_endpoint % category_id,
                headers=headers
            )

            data = response.json()

            courses = data['unit']['items']

            course_list = []

            ids = []

            for course in courses:

                index += 1

                course_id = str(course['id'])

                ids.append(course_id)

                name = course['title']

                url = host + course['url']

                description = course['headline']

                rating = course['rating']

                author = ', '.join([
                    instructor['display_name']
                    for instructor in course['visible_instructors']
                ])

                course_list.append([
                    index,
                    category_name,
                    url,
                    name,
                    description,
                    author,
                    rating,
                    ''
                ])

            ids_str = ','.join(ids)

            response = requests.get(
                host + prices_api_endpoint % ids_str,
                headers=headers
            )

            price_data = response.json()

            prices = price_data['courses']

            for i in range(len(ids)):

                try:
                    course_list[i][-1] = prices[
                        ids[i]
                    ]['price']['price_string']

                except:
                    course_list[i][-1] = 'No Price'

            writer.writerows(course_list)

            print(f"Completed: {category_name}")

        except Exception as e:

            print("Error:", e)