# Завантаження необхідних бібліотек
from lxml import etree as ET 

# Реєстрація неймспейсу 'xsi' 
NS_MAP = {'xsi': "http://www.w3.org/2001/XMLSchema-instance"}
ET.register_namespace('xsi', NS_MAP['xsi'])

# Початковий xml-файл
xml_file = 'dopamine_anatomy.xml'

# Оновлений файл та відповідна схема для валідації
new_xml_file = 'dopamine_anatomy_modified.xml'
new_xsd_file = 'dopamine_anatomy_modified.xsd' 

try:
    # Завантаження XML-дерева з файлу
    parser = ET.XMLParser(remove_blank_text=True) 
    tree = ET.parse(xml_file, parser)
    root = tree.getroot()

    # Прив'язка нової xsd-схеми для оновленого файлу
    attr_name = f"{{{NS_MAP['xsi']}}}noNamespaceSchemaLocation"
    
    if attr_name in root.attrib:
        root.set(attr_name, new_xsd_file)
        print(f"Нова xsd-схема для оновленого файлу: '{new_xsd_file}'.")
    else:
        print(f"Помилка")

    # Додавання нового елементу та його текстове значення - нове посилання у <SeeAlso>
    see_also_block = root.find('SeeAlso')
    if see_also_block is not None:
        new_link = ET.Element('ExternalLink') 
        new_link.set('url', 'http://www.scholarpedia.org/article/Reward') 
        new_link.text = 'Reward'
        see_also_block.append(new_link)
        print(" Новий елемент <ExternalLink> додано")
    else:
        print("Помилка додавання нового елементу")

    # Видалення існуючого елементу - блоку <Abstract>
    abstract_block = root.find('Abstract')
    if abstract_block is not None:
        root.remove(abstract_block)
        print("Елемент <Abstract> видалено")
    else:
        print("Помилка видалення елементу")

    # Модифікація текстового значення елементу - тексту у секції <Dopamine synapses>
    synapse_p = root.find("./Body/Section[@title='Dopamine synapses']/Paragraph")
    if synapse_p is not None:
        synapse_p.text = (
            "In the prefrontal cortex (PFC) of rats and primates, dopaminergic "
            "fibers make between 40-90% specialized synaptic contacts..."
        )
        print("Текст параграфа в <Dopamine synapses> розширено")
    else:
        print("Помилка модифікації текстового значення елементу")

    # Додавання нового атрибуту та його текстового значення - атрибуту 'approved="true"' до першого автора) 
    first_author = root.find("./AuthorInfo/Author")
    if first_author is not None:
        first_author.set('approved', 'true')
        print("Атрибут 'approved=true' додано до першого автора")
    else:
        print("Помилка додавання нового атрибуту")

    # Видалення існуючого атрибуту - атрибуту 'lang' з головного елемента <ScholarpediaArticle>
    if 'lang' in root.attrib:
        del root.attrib['lang']
        print("Атрибут 'lang' видалено з головного елемента")
    else:
        print("Помилка видалення атрибуту")

    # Модифікація існуючого атрибута - заміна 'status="curator"' на 'status="head_author"')
    curator_author = root.find("./AuthorInfo/Author[@status='curator']")
    if curator_author is not None:
        curator_author.set('status', 'head_author')
        print("Атрибут 'status' змінено на 'head_author'")
    else:
        print("Помилка модифікації існуючого атрибута")
    
    # Додавання ієрархії елементів глибиною 3 - структури відгуків для статті
    review_info = ET.Element("ReviewStructure")
    reviewer1 = ET.Element("Reviewer")
    reviewer1.set("ReviewerID", "Review_001")
    comment1 = ET.Element("Comment")
    comment1.text = "This article is so informative. I like it!"
    
    reviewer1.append(comment1)
    review_info.append(reviewer1)
    root.append(review_info)
    print("Додано 3-рівневу ієрархію <ReviewStructure>")

    # Розрахування кількості елементів, які не мають вкладених елементів
    leaf_elements = root.xpath("//*[not(*)]")
    count_leaf_elements = len(leaf_elements)
    print(f"Кількість елементів без вкладень: {count_leaf_elements}")

    # Розрахування кількості атрибутів за критерієм - атрибути, що є посиланнями
    url_attributes = root.xpath('//@*[starts-with(., "http")]')
    count_url_attributes = len(url_attributes)
    print(f"Кількість атрибутів-посилань: {count_url_attributes}")
    
    # Збереження модифікованого xml-документу
    tree.write(new_xml_file, encoding='UTF-8', xml_declaration=True, pretty_print=True)
    print(f"Модифікований xml-документ збережено у '{new_xml_file}'")

    # Програмна валідація за новою схемою
    print(f"Нова xsd-схема для валідації: '{new_xsd_file}'") 
    try:
        xsd_doc = ET.parse(new_xsd_file)
        schema = ET.XMLSchema(xsd_doc)
        
        is_valid = schema.validate(tree) 
        
        if is_valid:
            print("Валідація успішна")
        else:
            print("Помилка валідації")
            for error in schema.error_log:
                print(f"Помилка (Рядок {error.line}): {error.message}")
            raise Exception("XML невалідний, збереження скасовано")

    except Exception as e:
        print(f"Помилка під час валідації: {e}")
        raise

# Обробка помилок
except Exception as e:
    print(f"Сталася невідома помилка: {e}")