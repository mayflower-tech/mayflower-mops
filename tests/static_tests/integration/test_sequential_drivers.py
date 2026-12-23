import inspect

import pytest

from mops.base.driver_wrapper import DriverWrapperSessions
from mops.base.element import Element
from mops.playwright.play_element import PlayElement
from mops.selenium.elements.web_element import WebElement


DRIVERS = {
    'mocked_selenium_driver': WebElement,
    'mocked_play_driver': PlayElement,
}


def switch_driver(request, driver_fixture):
    DriverWrapperSessions.all_sessions = []
    return request.getfixturevalue(driver_fixture)


def assert_methods_from(element, source_cls):
    for name in ('click', 'click_outside', 'is_displayed'):
        actual = inspect.getattr_static(element, name)
        assert actual is inspect.getattr_static(source_cls, name), name


@pytest.mark.parametrize(
    ('first', 'second'),
    [
        ('mocked_play_driver', 'mocked_selenium_driver'),
        ('mocked_selenium_driver', 'mocked_play_driver'),
    ],
)
def test_new_subclass_after_driver_switch(request, first, second):
    class Input(Element):
        pass

    switch_driver(request, first)
    assert_methods_from(Element('locator'), DRIVERS[first])

    switch_driver(request, second)
    assert_methods_from(Input('locator'), DRIVERS[second])


def test_user_override_kept_after_driver_switch(request):
    class CustomInput(Element):
        def click(self):
            return 'custom'

    class NestedInput(CustomInput):
        pass

    switch_driver(request, 'mocked_play_driver')
    Element('locator')
    CustomInput('locator')

    switch_driver(request, 'mocked_selenium_driver')
    for element in (CustomInput('locator'), NestedInput('locator')):
        assert element.click() == 'custom'
        assert inspect.getattr_static(element, 'click_outside') is inspect.getattr_static(WebElement, 'click_outside')
